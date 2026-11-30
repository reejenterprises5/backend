#!/usr/bin/env python3
"""Sound effects: a small synthesized library, cue derivation from scenes.json,
and mixing under the narration (used by assemble.py). One system for the channel
(2026-11-30: merged the good ideas of the competing branch ccr-58e8754d: scene/chapter
swishes, pencil vs marker scribbles, round-robin variants). Sound effects yes, music never.

    python3 pipeline/sfx.py make [names]         # (re)generate channel/sfx/*.wav
    python3 pipeline/sfx.py cues EP              # print the cue list (light, no audio)
    pipeline/heavy.sh python3 pipeline/sfx.py preview EP --ss 40 --t 60 --out EP/work/sfx-preview.mp4
                                                 # re-assemble a short excerpt with the current mix (HEAVY)

Library (channel/sfx/, 48 kHz mono, made by code - no downloads, no licences):
    whoosh    filtered-noise sweep, 0.45 s  - a slide-in / a scene change
    swish     longer, deeper sweep, 0.9 s   - a chapter change
    pop       soft low "bloop", 0.12 s      - a label / text appears
    ding      soft bell, 1.2 s              - the orange spark / a key reveal
    thud      low soft knock, 0.4 s         - something lands (drops from the top)
    scribble  light pencil texture, 0.6 s   - an ink line / arrow / box draws in
    marker    felt-tip strokes, 0.7 s       - an ORANGE line / arrow / box draws in
Each cue plays one of `variants` (3) round-robin copies of its sound (small pitch
and level changes) so repeats don't sound mechanical. Scribbles stop when the
drawing finishes (cut to the element's `dur`).

Cues (auto; per-element `sfx: "<name>"` / `"none"` overrides):
    chapter change (cut)          -> swish    (priority 4)  `cut_lead_s` before the cut
    scene change (cut)            -> whoosh   (2)
    enter slide-* / from-*        -> whoosh   (3)
    enter from-top / slide-down   -> thud     (3)  at the landing (at + enter_dur)
    spark                         -> ding     (3)
    text/label in accent colour
      or underlined               -> ding     (3)
    text                          -> pop      (2)
    label                         -> pop      (2)
    path/arrow/unlabelled box drawn in (dur >= `draw_min_s`, length >= `draw_min_px`)
                                  -> scribble (1), marker if orange
    no auto cue: stickman/host/circle/image; anything on screen at the scene's first
    frame (it arrives with the cut, which has its own whoosh); short strokes (dashes
    drawn one by one); and "continuations" - an element whose identical sibling
    (same type/text/size/r/colour) was on screen in the 0.6 s before it appears
    (motion faked by re-showing a shape at new positions, or duplicate copies).
Rate limit: auto cues are kept in priority order only if no kept cue is within
`min_gap_s`, and at most `max_per_scene` auto cues per scene. Explicit `sfx`
overrides are always kept (an explicit `thud` on a sliding element plays at the
landing). Ep03 (53 scenes, 15 min) with the defaults: see `sfx.py cues`.

Level (owner, 2026-11-30: "heard no sound effects" at -18 dB): `volume_db` = each
effect's loudest 100 ms relative to the average speech level; -9 = clearly
audible but under the voice. A look-ahead peak limiter keeps the sum under
`ceiling_dbfs` (-1.5) without lowering the whole track.

Settings: channel/sfx/config.json (enabled, volume_db, min_gap_s, max_per_scene,
trim_db, auto, cut_lead_s, draw_min_s, draw_min_px, variants, ceiling_dbfs).
"""
from __future__ import annotations

import argparse
import json
import math
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

from common import CHANNEL, episode_dir, load_json, load_script, save_json

SR = 48000
SFX_DIR = CHANNEL / "sfx"
CONFIG = SFX_DIR / "config.json"
DEFAULTS = {
    "enabled": True,
    "volume_db": -9.0,
    "min_gap_s": 2.0,
    "max_per_scene": 2,
    "trim_db": {"whoosh": 0.0, "swish": 0.0, "pop": 0.0, "ding": -2.0, "thud": 0.0, "scribble": -2.0, "marker": -2.0},
    "auto": {"chapter": "swish", "cut": "whoosh", "slide": "whoosh", "drop": "thud", "spark": "ding",
             "highlight": "ding", "text": "pop", "label": "pop", "draw": "scribble", "draw_accent": "marker"},
    "cut_lead_s": 0.12,
    "draw_min_s": 0.3,
    "draw_min_px": 150,
    "variants": 3,
    "ceiling_dbfs": -1.5,
}
AUTO_PRIORITY = {"chapter": 4, "slide": 3, "drop": 3, "spark": 3, "highlight": 3, "cut": 2, "text": 2, "label": 2,
                 "draw": 1, "draw_accent": 1}
DROPS = {"from-top", "slide-down"}
VARIANTS = [(1.0, 0.0), (1.06, -1.0), (0.95, -0.5)]  # (pitch/speed factor, gain dB) for round-robin copies
EXPLICIT_PRIORITY = 9


# ---------------------------------------------------------------- synthesis
def _svf_bandpass(x: np.ndarray, fc: np.ndarray, q: float) -> np.ndarray:
    """Time-varying state-variable band-pass (TPT form, stable for any fc < SR/2)."""
    y = np.empty_like(x)
    ic1 = ic2 = 0.0
    k = 1.0 / q
    for i in range(len(x)):
        g = math.tan(math.pi * min(fc[i], SR * 0.45) / SR)
        a1 = 1.0 / (1.0 + g * (g + k))
        v3 = x[i] - ic2
        v1 = a1 * ic1 + g * a1 * v3
        v2 = ic2 + g * v1
        ic1, ic2 = 2 * v1 - ic1, 2 * v2 - ic2
        y[i] = v1
    return y


def _lowpass(x: np.ndarray, fc: float) -> np.ndarray:
    a = math.exp(-2 * math.pi * fc / SR)
    y = np.empty_like(x)
    s = 0.0
    for i in range(len(x)):
        s = (1 - a) * x[i] + a * s
        y[i] = s
    return y


def _edges(x: np.ndarray, ms=4.0) -> np.ndarray:
    n = max(1, int(SR * ms / 1000))
    x = x.copy()
    x[:n] *= np.linspace(0, 1, n)
    x[-n:] *= np.linspace(1, 0, n)
    return x


def make_whoosh(rng):
    d = 0.45
    t = np.arange(int(SR * d)) / SR
    u = t / d
    fc = 350 * 5.5 ** np.sin(np.pi * u ** 0.8)            # 350 Hz -> ~1.9 kHz -> back down
    air = _svf_bandpass(_svf_bandpass(rng.standard_normal(len(t)), fc, 1.2), fc, 1.2)  # 2 stages: airy, not hissy
    air = _lowpass(_lowpass(air, 4500), 4500)
    body = _lowpass(_lowpass(rng.standard_normal(len(t)), 400), 400) * 0.08
    env = np.sin(np.pi * u ** 0.75) ** 2                    # swells, peaks ~40%, tails off
    return (air + body) * env


def make_pop(rng):
    d = 0.12
    t = np.arange(int(SR * d)) / SR
    f = 480 + 360 * np.exp(-t / 0.012)                       # quick pitch drop = soft "bloop"
    ph = 2 * np.pi * np.cumsum(f) / SR
    env = (1 - np.exp(-t / 0.002)) * np.exp(-t / 0.028)
    return _lowpass((np.sin(ph) + 0.12 * np.sin(2 * ph)) * env, 3500)


def make_ding(rng):
    d = 1.2
    t = np.arange(int(SR * d)) / SR
    f0 = 1046.5                                              # C6, soft glassy bell
    out = np.zeros_like(t)
    for ratio, amp, dec in ((1.0, 1.0, 0.42), (2.01, 0.22, 0.22), (3.0, 0.07, 0.14), (4.17, 0.03, 0.08)):
        out += amp * np.sin(2 * np.pi * f0 * ratio * t) * np.exp(-t / dec)
    out += 0.35 * np.sin(2 * np.pi * f0 * 1.5 * t) * np.exp(-t / 0.3)   # a quiet fifth = "spark"
    return out * (1 - np.exp(-t / 0.004))


def make_thud(rng):
    d = 0.4
    t = np.arange(int(SR * d)) / SR
    f = 68 + 52 * np.exp(-t / 0.035)                         # 120 -> 68 Hz; 2nd harmonic so phones hear it
    ph = 2 * np.pi * np.cumsum(f) / SR
    tone = (np.sin(ph) + 0.45 * np.sin(2 * ph)) * (1 - np.exp(-t / 0.003)) * np.exp(-t / 0.09)
    knock = _lowpass(_lowpass(_lowpass(rng.standard_normal(len(t)), 300), 300), 300) * np.exp(-t / 0.025) * 12
    x = _lowpass(_lowpass(tone + knock, 900), 900)
    return x - _lowpass(x, 30)                               # high-pass: no DC / sub-rumble


def make_scribble(rng):
    d = 0.6
    t = np.arange(int(SR * d)) / SR
    fc = np.full(len(t), 3000.0)
    grit = _lowpass(_svf_bandpass(_svf_bandpass(rng.standard_normal(len(t)), fc, 1.0), fc, 1.0), 6000)
    strokes = np.zeros_like(t)
    pos = 0.0
    while pos < d:                                           # irregular short pencil strokes
        ln = rng.uniform(0.06, 0.12)
        m = (t >= pos) & (t < pos + ln)
        strokes[m] = rng.uniform(0.6, 1.0) * np.sin(np.pi * (t[m] - pos) / ln) ** 1.5
        pos += ln + rng.uniform(0.01, 0.03)
    return grit * strokes * np.sin(np.pi * t / d) ** 0.5


def make_swish(rng):
    """Chapter change: a longer, deeper, two-stage sweep (reads as 'page turn', not 'slide')."""
    d = 0.9
    t = np.arange(int(SR * d)) / SR
    u = t / d
    fc = 220 * 6.0 ** np.sin(np.pi * u ** 0.7)             # 220 Hz -> ~1.3 kHz -> back down
    air = _svf_bandpass(_svf_bandpass(rng.standard_normal(len(t)), fc, 0.9), fc, 0.9)
    air = _lowpass(_lowpass(air, 3500), 3500)
    body = _lowpass(_lowpass(rng.standard_normal(len(t)), 250), 250) * 0.12
    env = np.sin(np.pi * u ** 0.6) ** 2
    return (air + body) * env


def make_marker(rng):
    """Felt-tip marker: lower, smoother and longer strokes than the pencil scribble."""
    d = 0.7
    t = np.arange(int(SR * d)) / SR
    fc = np.full(len(t), 1700.0)
    grit = _lowpass(_svf_bandpass(_svf_bandpass(rng.standard_normal(len(t)), fc, 0.8), fc, 0.8), 4000)
    strokes = np.zeros_like(t)
    pos = 0.0
    while pos < d:
        ln = rng.uniform(0.12, 0.22)
        m = (t >= pos) & (t < pos + ln)
        strokes[m] = rng.uniform(0.7, 1.0) * np.sin(np.pi * (t[m] - pos) / ln) ** 1.2
        pos += ln + rng.uniform(0.02, 0.05)
    return grit * strokes * np.sin(np.pi * t / d) ** 0.4


# order matters: the seed of each sound is 1000 + its index (new sounds go at the end)
SOUNDS = {"whoosh": make_whoosh, "pop": make_pop, "ding": make_ding, "thud": make_thud, "scribble": make_scribble,
          "swish": make_swish, "marker": make_marker}


def write_wav(path: Path, x: np.ndarray):
    pcm = (np.clip(x, -1, 1) * 32767).astype(np.int16)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(pcm.tobytes())


def read_wav(path: Path) -> np.ndarray:
    with wave.open(str(path), "rb") as w:
        if w.getframerate() != SR or w.getnchannels() != 1 or w.getsampwidth() != 2:
            raise ValueError(f"{path}: expected 48 kHz mono 16-bit")
        return np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float64) / 32768


def make_library(names=None) -> list[Path]:
    """Deterministic (fixed seed per sound): regenerating gives the same files."""
    SFX_DIR.mkdir(parents=True, exist_ok=True)
    out = []
    for i, name in enumerate(SOUNDS):
        if names and name not in names:
            continue
        x = _edges(SOUNDS[name](np.random.default_rng(1000 + i)))
        x = x / np.max(np.abs(x)) * 10 ** (-3 / 20)        # stored at -3 dBFS peak; level is set when mixing
        write_wav(SFX_DIR / f"{name}.wav", x)
        out.append(SFX_DIR / f"{name}.wav")
    return out


def load_sound(name: str) -> np.ndarray:
    p = SFX_DIR / f"{name}.wav"
    if not p.exists():
        make_library([name])
    return read_wav(p)


def variant(x: np.ndarray, k: int) -> np.ndarray:
    """Round-robin copy k of a sound: resampled (pitch + length change) and slightly re-levelled.
    k = 0 is the stored file unchanged."""
    f, g = VARIANTS[k % len(VARIANTS)]
    if f != 1.0:
        n = int(len(x) / f)
        x = np.interp(np.arange(n) * f, np.arange(len(x)), x)
    return x * 10 ** (g / 20)


def fit_length(x: np.ndarray, seconds: float | None) -> np.ndarray:
    """Cut a sound to `seconds` with a 40 ms fade-out (scribbles stop when the drawing stops)."""
    if not seconds:
        return x
    n = int(SR * seconds)
    if n >= len(x):
        return x
    y = x[:n].copy()
    f = min(n, int(SR * 0.04))
    y[n - f:] *= np.linspace(1, 0, f)
    return y


def config() -> dict:
    cfg = json.loads(json.dumps(DEFAULTS))
    user = load_json(CONFIG, {}) or {}
    for k, v in user.items():
        if isinstance(v, dict) and isinstance(cfg.get(k), dict):
            cfg[k].update(v)
        elif not k.startswith("_"):
            cfg[k] = v
    return cfg


# ---------------------------------------------------------------- cues
def stroke_length(el: dict) -> float:
    """Drawn length in px of a path / arrow / box outline (0 for other types)."""
    t = el.get("type")
    if t == "path":
        pts = el.get("points") or []
        return float(sum(math.dist(a, b) for a, b in zip(pts, pts[1:])))
    if t == "arrow":
        return float(math.dist(el["from"], el["to"]))
    if t == "box":
        x0, y0, x1, y1 = el["xy"]
        return 2.0 * (abs(x1 - x0) + abs(y1 - y0))
    return 0.0


def auto_kind(el: dict, cfg: dict | None = None) -> str | None:
    """Which auto rule an element's entrance falls under (None = no auto cue)."""
    cfg = cfg or DEFAULTS
    if el.get("enter"):
        return "drop" if el["enter"] in DROPS else "slide"
    t = el.get("type")
    if t == "spark":
        return "spark"
    if t in ("text", "label"):
        if el.get("color") == "accent" or el.get("underline"):
            return "highlight"
        return t
    if t in ("path", "arrow") or (t == "box" and not el.get("label")):
        if float(el.get("dur", 0.5)) >= float(cfg.get("draw_min_s", 0.3)) and \
                stroke_length(el) >= float(cfg.get("draw_min_px", 150)):
            return "draw_accent" if el.get("color") == "accent" else "draw"
    return None


def landing(el: dict) -> float:
    """Seconds from an element's `at` to the moment a sliding element lands (0 if it doesn't slide)."""
    if not el.get("enter"):
        return 0.0
    from stickman import SLIDE_DUR
    return float(el.get("enter_dur", SLIDE_DUR)) * 0.95


CONTINUATION_S = 0.6


def shape_key(el: dict) -> tuple:
    """Elements with the same key are 'the same thing' (used to spot faked motion)."""
    # `enter` is part of the key: a diagram sliding in is a new entrance, not a continuation of
    # some same-coloured path that happens to be on screen already.
    return (el.get("type"), el.get("text", el.get("label")), el.get("r"), el.get("size"), el.get("h"),
            el.get("color"), el.get("enter"))


def continuations(els: list, seg: dict, words: int) -> set:
    """Indexes of elements that continue an identical sibling rather than enter: motion faked
    by re-showing the same shape at successive positions (a blink stepping along a cable, a
    moving fish), or identical copies appearing together. A sibling counts if it was on screen
    at any point in the CONTINUATION_S before this element appears."""
    from render_scenes import resolve_time
    span = []
    for el in els:
        a0 = resolve_time(el.get("at"), seg, words)
        a1 = resolve_time(el["until"], seg, words) if "until" in el else float("inf")
        span.append((a0, a1))
    out = set()
    for i, el in enumerate(els):
        k, (a0, _) = shape_key(el), span[i]
        for j, other in enumerate(els):
            if j == i or shape_key(other) != k:
                continue
            b0, b1 = span[j]
            earlier = b0 < a0 or (b0 == a0 and j < i)
            if earlier and b1 >= a0 - CONTINUATION_S:  # still on screen, or left < 0.6 s ago
                out.add(i)
                break
    return out


def derive_cues(timing: dict, scenes: dict, words: dict, cfg: dict | None = None) -> dict:
    """Pick sparse SFX cues from element entrances. Times are absolute (seconds in the
    final video): segment start (which already includes every earlier pause) + the
    element's `at` resolved like render_scenes does."""
    from render_scenes import resolve_time  # local: render_scenes imports this module's names lazily too
    cfg = cfg or config()
    cands = []
    chapter_starts = [c["start"] for c in timing.get("chapters", [])[1:]]
    for n, seg in enumerate(timing["segments"]):
        pid = seg["id"]
        els = scenes.get(pid, {}).get("elements", [])
        if n:  # the cut into this scene: a chapter swish or a scene whoosh, just before the cut
            kind = "chapter" if any(abs(seg["start"] - c) < 0.05 for c in chapter_starts) else "cut"
            sound = cfg["auto"].get(kind)
            if sound:
                cands.append({"t": round(max(0.0, seg["start"] - float(cfg.get("cut_lead_s", 0.12))), 3),
                              "scene": pid, "element": None, "type": "cut", "text": "", "sound": sound,
                              "why": f"auto: {kind}", "prio": AUTO_PRIORITY[kind]})
        cont = continuations(els, seg, words.get(pid, 1))
        for i, el in enumerate(els):
            rel = resolve_time(el.get("at"), seg, words.get(pid, 1))
            if rel >= seg["duration"]:
                continue
            base = {"t": round(seg["start"] + rel, 3), "scene": pid, "element": i, "type": el.get("type"),
                    "text": el.get("text", el.get("label", ""))}
            if "sfx" in el:
                if el["sfx"] in (None, "none"):
                    continue
                if el["sfx"] == "thud" and el.get("enter"):  # a thud belongs to the landing, not the start
                    base["t"] = round(base["t"] + landing(el), 3)
                cands.append(dict(base, sound=el["sfx"], why="override", prio=EXPLICIT_PRIORITY))
                continue
            kind = auto_kind(el, cfg)
            sound = cfg["auto"].get(kind) if kind else None
            if not sound:
                continue
            if kind not in ("slide", "drop") and rel <= 0.05:
                continue  # already on screen when the scene cuts in: arrives with the cut, not an entrance
            if i in cont:
                continue  # same shape re-shown (faked motion / duplicate): not a new entrance
            if kind == "drop":
                base["t"] = round(base["t"] + landing(el), 3)
            if kind in ("draw", "draw_accent"):
                base["dur"] = round(max(0.25, float(el.get("dur", 0.5))), 3)  # scribble stops with the drawing
            cands.append(dict(base, sound=sound, why=f"auto: {kind}", prio=AUTO_PRIORITY[kind]))
    gap, per_scene = float(cfg["min_gap_s"]), int(cfg.get("max_per_scene") or 10 ** 6)
    kept, dropped, count = [], [], {}
    for c in sorted(cands, key=lambda c: (-c["prio"], c["t"])):
        near = next((k for k in kept if abs(k["t"] - c["t"]) < gap), None)
        if c["prio"] == EXPLICIT_PRIORITY:
            if near:
                c["note"] = f"within {gap} s of {near['sound']} at {near['t']} (kept: explicit)"
        elif near:
            dropped.append(dict(c, dropped=f"within {gap} s of {near['sound']} at {near['t']}")); continue
        elif c["type"] != "cut" and count.get(c["scene"], 0) >= per_scene:
            dropped.append(dict(c, dropped=f"scene already has {per_scene} cues")); continue
        if c["prio"] != EXPLICIT_PRIORITY and c["type"] != "cut":
            count[c["scene"]] = count.get(c["scene"], 0) + 1  # the cap counts auto entrance cues (not cuts, not explicit)
        kept.append(c)
    strip = lambda c: {k: v for k, v in c.items() if k != "prio"}
    kept.sort(key=lambda c: c["t"])
    rr = {}
    for c in kept:  # round-robin variants per sound, in time order
        c["variant"] = rr.get(c["sound"], 0) % max(1, int(cfg.get("variants", 1)))
        rr[c["sound"]] = rr.get(c["sound"], 0) + 1
    total = timing.get("total") or (timing["segments"][-1]["end"] if timing["segments"] else 0)
    return {"enabled": bool(cfg["enabled"]), "volume_db": cfg["volume_db"], "min_gap_s": gap,
            "max_per_scene": cfg.get("max_per_scene"),
            "per_minute": round(len(kept) / (total / 60), 1) if total else None,
            "cues": [strip(c) for c in kept],
            "dropped": [strip(c) for c in sorted(dropped, key=lambda c: c["t"])]}


def episode_cues(ep: Path, timing: dict, cfg: dict | None = None) -> dict:
    script = load_script(ep)
    scenes = load_json(ep / "scenes.json", {}) or {}
    words = {p["id"]: len(p["tts_text"].split()) for p in script["paragraphs"]}
    return derive_cues(timing, scenes, words, cfg)


# ---------------------------------------------------------------- mixing
def _win_db(x: np.ndarray, win: int) -> np.ndarray:
    n = len(x) // win
    if n == 0:
        return np.array([20 * math.log10(max(np.sqrt(np.mean(x ** 2)) if len(x) else 0, 1e-9))])
    p = np.mean(x[: n * win].reshape(n, win) ** 2, axis=1)
    return 10 * np.log10(np.maximum(p, 1e-18))


def speech_level_db(voice: np.ndarray) -> float:
    """Average speech level (dBFS RMS) over 100 ms windows that contain speech (gate -45 dBFS)."""
    db = _win_db(voice, SR // 10)
    act = db[db > -45]
    if not len(act):
        return -20.0
    return float(10 * np.log10(np.mean(10 ** (act / 10))))


def sound_peak_db(x: np.ndarray) -> float:
    """Level of the loudest 100 ms of a sound (dBFS RMS, 10 ms hop)."""
    win, hop = SR // 10, SR // 100
    if len(x) <= win:
        return float(20 * np.log10(max(np.sqrt(np.mean(x ** 2)), 1e-9)))
    c = np.concatenate([[0.0], np.cumsum(x ** 2)])
    starts = np.arange(0, len(x) - win + 1, hop)
    p = (c[starts + win] - c[starts]) / win
    return float(10 * np.log10(max(p.max(), 1e-18)))


def mix(voice: np.ndarray, cues: dict, cfg: dict | None = None) -> tuple[np.ndarray, dict]:
    """voice: float mono at SR (already loudness-normalized). Returns (mixed, stats)."""
    cfg = cfg or config()
    out = voice.astype(np.float64).copy()
    speech = speech_level_db(voice)
    stats = {"speech_level_dbfs": round(speech, 1), "sfx_peak_dbfs": {}, "placed": 0}
    if not cues["enabled"]:
        return out, stats
    cache = {}
    nvar = max(1, int(cfg.get("variants", 1)))
    for c in cues["cues"]:
        key = (c["sound"], c.get("variant", 0) % nvar)
        if key not in cache:
            base = load_sound(c["sound"])
            target = speech + float(cfg["volume_db"]) + float(cfg["trim_db"].get(c["sound"], 0.0))
            g = 10 ** ((target - sound_peak_db(base)) / 20)   # level set on the stored sound; variants differ by <= 1 dB
            cache[key] = variant(base, key[1]) * g
            stats["sfx_peak_dbfs"].setdefault(c["sound"], round(target, 1))
        x = fit_length(cache[key], c.get("dur"))
        s = int(round(c["t"] * SR))
        if s >= len(out):
            continue
        e = min(len(out), s + len(x))
        out[s:e] += x[: e - s]
        stats["placed"] += 1
    out, red = limit(out, float(cfg.get("ceiling_dbfs", -1.5)))
    stats["limiter_max_reduction_db"] = red
    stats["peak_dbfs"] = round(20 * math.log10(max(float(np.max(np.abs(out))), 1e-9)), 2)
    return out, stats


def limit(x: np.ndarray, ceiling_dbfs: float = -1.5, window_ms: float = 20.0):
    """Look-ahead peak limiter. Only the ~20 ms around each over-ceiling peak are turned
    down, so the track's overall loudness is not lowered (the old code trimmed the whole
    track). Gain = min of the needed gain over a +-window/2 hold, then smoothed with a
    Hann window of the same width - the smoothed gain never exceeds what a peak needs, so
    the output never exceeds the ceiling, and the gain changes without clicks.
    Works region by region (peaks are rare), so it is fast on a 15-min track.
    Returns (limited, max gain reduction in dB)."""
    from numpy.lib.stride_tricks import sliding_window_view
    ceil = 10 ** (ceiling_dbfs / 20)
    a = np.abs(x)
    over = np.nonzero(a > ceil)[0]
    if not len(over):
        return x, 0.0
    half = max(1, int(SR * window_ms / 2000))
    win = np.hanning(2 * half + 3)[1:-1]
    win /= win.sum()
    y = x.copy()
    worst = 1.0
    breaks = np.nonzero(np.diff(over) > 4 * half)[0]
    for grp in np.split(over, breaks + 1):
        s, e = max(0, grp[0] - 3 * half), min(len(x), grp[-1] + 3 * half + 1)
        need = np.minimum(1.0, ceil / np.maximum(a[s:e], 1e-12))
        padded = np.concatenate([np.ones(half), need, np.ones(half)])
        hold = sliding_window_view(padded, 2 * half + 1).min(axis=1)
        g = np.convolve(np.concatenate([np.ones(half), hold, np.ones(half)]), win, mode="valid")
        g = np.minimum(g, 1.0)
        y[s:e] *= g
        worst = min(worst, float(g.min()))
    y = np.clip(y, -ceil, ceil)  # numerical safety only
    return y, round(20 * math.log10(max(worst, 1e-9)), 2)


def read_audio(path: Path) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.int16).astype(np.float64) / 32768


def measure(voice: np.ndarray, effects: np.ndarray, cues: list, t0: float = 0.0) -> dict:
    """Levels of the effects vs the speech, from the separate tracks (dBFS).
    speech_level = average speech level (100 ms windows above -45 dBFS, as used for mixing);
    per cue: the effect's loudest 100 ms and its sample peak."""
    out = {"speech_level_dbfs": round(speech_level_db(voice), 1),
           "speech_loudest_100ms_dbfs": round(sound_peak_db(voice), 1),
           "speech_sample_peak_dbfs": round(20 * math.log10(max(float(np.abs(voice).max()), 1e-9)), 1), "cues": []}
    for c in cues:
        s = int((c["t"] - t0) * SR)
        if s < 0 or s >= len(effects):
            continue
        seg = effects[s: s + int(SR * 1.3)]
        out["cues"].append({"t": c["t"], "sound": c["sound"], "loudest_100ms_dbfs": round(sound_peak_db(seg), 1),
                            "sample_peak_dbfs": round(20 * math.log10(max(float(np.abs(seg).max()), 1e-9)), 1)})
    if out["cues"]:
        l100 = [q["loudest_100ms_dbfs"] for q in out["cues"]]
        out["effects_loudest_100ms_range_dbfs"] = [min(l100), max(l100)]
        out["effects_vs_speech_db"] = [round(min(l100) - out["speech_level_dbfs"], 1),
                                       round(max(l100) - out["speech_level_dbfs"], 1)]
    return out


def preview(ep: Path, ss: float, dur: float, out: Path, enabled: bool = True) -> dict:
    """HEAVY. Re-assemble only [ss, ss+dur] of an episode with the current sfx settings and the
    existing scene renders (no subtitles): a quick audible check for the owner. Writes out
    (.mp4) and out.json (cues + measured levels)."""
    import tempfile
    from assemble import build_narration
    from common import ffprobe_duration
    from final_check import loudness
    timing = load_json(ep / "work" / "timing.json")
    if not timing:
        sys.exit("work/timing.json missing (build_timing.py)")
    cfg = config()
    if not enabled:
        cfg["enabled"] = False
    segs = [g for g in timing["segments"] if g["end"] > ss and g["start"] < ss + dur]
    files = [ep / "work" / "renders" / "scenes" / f"{g['id']}.mp4" for g in segs]
    missing = [f.name for f in files if not f.exists()]
    if missing:
        sys.exit(f"missing scene renders: {missing}")
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        narr = td / "narration.wav"
        build_narration(ep, timing, narr)                     # whole track: same loudnorm as the real assembly
        voice = read_audio(narr)
        cues = episode_cues(ep, timing, cfg)
        mixed, stats = mix(voice, cues, cfg)
        a, b = int(ss * SR), int((ss + dur) * SR)
        write_wav(td / "excerpt.wav", mixed[a:b])
        lst = td / "list.txt"
        lst.write_text("".join(f"file '{f}'\n" for f in files))
        off = ss - segs[0]["start"]
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst),
                        "-i", str(td / "excerpt.wav"), "-ss", f"{off:.3f}", "-t", f"{dur:.3f}", "-map", "0:v",
                        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-threads", "4", "-an",
                        str(td / "pic.mp4")], check=True)
        out.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(td / "pic.mp4"), "-i", str(td / "excerpt.wav"),
                        "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
                        "-movflags", "+faststart", str(out)], check=True)
        in_win = [c for c in cues["cues"] if ss <= c["t"] < ss + dur]
        lev = measure(voice[a:b], (mixed - voice)[a:b], in_win, ss)
    lufs, tp = loudness(out, with_peak=True)
    rep = {"episode": ep.name, "window_s": [ss, ss + dur], "out": str(out), "duration_s": ffprobe_duration(out),
           "volume_db": cfg["volume_db"], "enabled": cfg["enabled"], "cues_in_window": len(in_win),
           "per_minute_in_window": round(len(in_win) / (dur / 60), 1), "episode_per_minute": cues.get("per_minute"),
           "clip_lufs": lufs, "clip_true_peak_dbtp": tp, "mix": stats, "levels": lev,
           "cues": [{k: c[k] for k in ("t", "sound", "scene", "why")} for c in in_win]}
    save_json(out.with_suffix(".json"), rep)
    return rep


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    m = sub.add_parser("make", help="(re)generate channel/sfx/*.wav")
    m.add_argument("names", nargs="*")
    c = sub.add_parser("cues", help="print the cue list for an episode (needs work/timing.json)")
    c.add_argument("episode")
    pv = sub.add_parser("preview", help="HEAVY: re-assemble a short excerpt with the current mix (no subtitles)")
    pv.add_argument("episode")
    pv.add_argument("--ss", type=float, default=0.0, help="start (s)")
    pv.add_argument("--t", type=float, default=60.0, help="length (s)")
    pv.add_argument("--out", help="default EP/work/sfx-preview.mp4")
    pv.add_argument("--no-sfx", action="store_true")
    a = ap.parse_args()
    if a.cmd == "preview":
        ep = episode_dir(a.episode)
        rep = preview(ep, a.ss, a.t, Path(a.out) if a.out else ep / "work" / "sfx-preview.mp4", not a.no_sfx)
        lv = rep["levels"]
        for q in lv["cues"]:
            print(f"  {q['t']:7.2f}s {q['sound']:<8} loudest 100 ms {q['loudest_100ms_dbfs']:6.1f} dBFS, "
                  f"sample peak {q['sample_peak_dbfs']:6.1f} dBFS")
        print(f"speech level {lv['speech_level_dbfs']} dBFS (loudest 100 ms {lv['speech_loudest_100ms_dbfs']}, "
              f"sample peak {lv['speech_sample_peak_dbfs']}); effects vs speech {lv.get('effects_vs_speech_db')} dB; "
              f"{rep['cues_in_window']} cues ({rep['per_minute_in_window']}/min here, {rep['episode_per_minute']}/min "
              f"episode); clip {rep['clip_lufs']} LUFS, true peak {rep['clip_true_peak_dbtp']} dBTP -> {rep['out']}")
        return
    if a.cmd == "make":
        for p in make_library(a.names):
            x = read_wav(p)
            print(f"{p}  {len(x) / SR:.2f}s  loudest 100 ms {sound_peak_db(x):.1f} dBFS")
        return
    ep = episode_dir(a.episode)
    timing = load_json(ep / "work" / "timing.json")
    if not timing:
        sys.exit("work/timing.json missing (build_timing.py)")
    res = episode_cues(ep, timing)
    for q in res["cues"]:
        print(f"{q['t']:8.2f}s  {q['sound']:<8} {q['scene']} #{q['element']} {q['type']} {q['text']!r}  ({q['why']})")
    print(f"{len(res['cues'])} cues kept, {len(res['dropped'])} dropped (min gap {res['min_gap_s']} s, "
          f"max {res['max_per_scene']}/scene), enabled={res['enabled']}")


if __name__ == "__main__":
    main()
