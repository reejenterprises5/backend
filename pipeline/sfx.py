#!/usr/bin/env python3
"""Sound effects: a small synthesized library, cue derivation from scenes.json,
and mixing under the narration (used by assemble.py).

    python3 pipeline/sfx.py make                 # (re)generate channel/sfx/*.wav
    python3 pipeline/sfx.py cues EP              # print the cue list (light, no audio)

Library (channel/sfx/, 48 kHz mono, made by code - no downloads, no licences):
    whoosh    filtered-noise sweep, 0.45 s  - something slides into frame
    pop       soft low "bloop", 0.12 s      - a label / text appears
    ding      soft bell, 1.2 s              - the orange spark / a key reveal
    thud      low soft knock, 0.4 s         - something lands (override only)
    scribble  light pencil texture, 0.6 s   - drawing-in (override only)

Cues (auto, from element entrances; per-element `sfx: "<name>"` / `"none"` overrides):
    enter slide-*                 -> whoosh   (priority 3)
    spark                         -> ding     (3)
    text/label in accent colour
      or underlined               -> ding     (3)
    text                          -> pop      (2)
    label                         -> pop      (1)
    no auto cue: other types (path, circle, box, arrow, stickman - so dashed
    lines drawn dash by dash stay silent); anything on screen at the scene's
    first frame (it arrives with the cut); and "continuations" - an element whose
    identical sibling (same type/text/size/r/colour) was on screen in the 0.6 s
    before it appears (motion faked by re-showing a shape at new positions,
    e.g. the blink stepping along a cable, or duplicate copies).
Sparse by design: auto cues are kept in priority order only if no kept cue is
within `min_gap_s`, and at most `max_per_scene` (default 1) auto cues per scene.
Explicit `sfx` overrides are always kept and do not use up the scene's quota.
Ep03 (53 scenes, 15 min): ~3.4 cues/min with the defaults.

Settings: channel/sfx/config.json (enabled, volume_db, min_gap_s, max_per_scene,
trim_db, auto). volume_db = level of each effect's loudest 100 ms relative to
the average speech level (-18 = 18 dB under the voice).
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
    "volume_db": -18.0,
    "min_gap_s": 1.5,
    "max_per_scene": 1,
    "trim_db": {"whoosh": 0.0, "pop": 0.0, "ding": -2.0, "thud": 0.0, "scribble": -3.0},
    "auto": {"slide": "whoosh", "spark": "ding", "highlight": "ding", "text": "pop", "label": "pop"},
}
AUTO_PRIORITY = {"slide": 3, "spark": 3, "highlight": 3, "text": 2, "label": 1}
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


SOUNDS = {"whoosh": make_whoosh, "pop": make_pop, "ding": make_ding, "thud": make_thud, "scribble": make_scribble}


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
def auto_kind(el: dict) -> str | None:
    """Which auto rule an element's entrance falls under (None = no auto cue)."""
    if el.get("enter"):
        return "slide"
    t = el.get("type")
    if t == "spark":
        return "spark"
    if t in ("text", "label"):
        if el.get("color") == "accent" or el.get("underline"):
            return "highlight"
        return t
    return None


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
    for seg in timing["segments"]:
        pid = seg["id"]
        els = scenes.get(pid, {}).get("elements", [])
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
                cands.append(dict(base, sound=el["sfx"], why="override", prio=EXPLICIT_PRIORITY))
                continue
            kind = auto_kind(el)
            sound = cfg["auto"].get(kind) if kind else None
            if not sound:
                continue
            if kind != "slide" and rel <= 0.05:
                continue  # already on screen when the scene cuts in: arrives with the cut, not an entrance
            if i in cont:
                continue  # same shape re-shown (faked motion / duplicate): not a new entrance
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
        elif count.get(c["scene"], 0) >= per_scene:
            dropped.append(dict(c, dropped=f"scene already has {per_scene} cues")); continue
        if c["prio"] != EXPLICIT_PRIORITY:
            count[c["scene"]] = count.get(c["scene"], 0) + 1  # the per-scene cap counts auto cues only
        kept.append(c)
    strip = lambda c: {k: v for k, v in c.items() if k != "prio"}
    return {"enabled": bool(cfg["enabled"]), "volume_db": cfg["volume_db"], "min_gap_s": gap,
            "max_per_scene": cfg.get("max_per_scene"),
            "cues": [strip(c) for c in sorted(kept, key=lambda c: c["t"])],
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
    for c in cues["cues"]:
        if c["sound"] not in cache:
            x = load_sound(c["sound"])
            target = speech + float(cfg["volume_db"]) + float(cfg["trim_db"].get(c["sound"], 0.0))
            g = 10 ** ((target - sound_peak_db(x)) / 20)
            cache[c["sound"]] = x * g
            stats["sfx_peak_dbfs"][c["sound"]] = round(target, 1)
        x = cache[c["sound"]]
        s = int(round(c["t"] * SR))
        if s >= len(out):
            continue
        e = min(len(out), s + len(x))
        out[s:e] += x[: e - s]
        stats["placed"] += 1
    peak = float(np.max(np.abs(out))) if len(out) else 0.0
    ceiling = 10 ** (-1.0 / 20)
    if peak > ceiling:  # never clip: a gentle overall trim (sfx are ~18 dB down, so this is rare)
        out *= ceiling / peak
        stats["trimmed_db"] = round(20 * math.log10(ceiling / peak), 2)
    stats["peak_dbfs"] = round(20 * math.log10(max(float(np.max(np.abs(out))), 1e-9)), 2)
    return out, stats


def read_audio(path: Path) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.int16).astype(np.float64) / 32768


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    m = sub.add_parser("make", help="(re)generate channel/sfx/*.wav")
    m.add_argument("names", nargs="*")
    c = sub.add_parser("cues", help="print the cue list for an episode (needs work/timing.json)")
    c.add_argument("episode")
    a = ap.parse_args()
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
