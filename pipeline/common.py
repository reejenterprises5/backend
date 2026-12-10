"""Shared helpers for the YouTube episode pipeline.

Every episode lives in episodes/<slug>/ with this layout:

    state.json          pipeline status + approval gates
    01-outline.md       step 1 output (approved by the owner)
    02-script.md        step 2 output (approved by the owner)
    script.json         parsed script (paragraph ids, tts text, visual notes)
    scenes.json         step 5 scene specs, one entry per paragraph id
    work/               EVERYTHING intermediate (voice clips, scenes, frames,
                        renders). Deleted by the asset-cleaner after delivery.
    final/              the only things kept long-term
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
EPISODES = REPO / "episodes"
CHANNEL = REPO / "channel"
VOICE_SAMPLE_DIR = CHANNEL / "voice"

STEPS = [
    "setup",
    "idea",
    "script",
    "voiceover",
    "voice_check",
    "visuals",
    "assembly",
    "final_check",
    "delivered",
    "cleaned",
]

# Gates the owner must approve. Nothing downstream may start until approved.
GATES = {
    "outline": "idea",
    "script": "script",
    "voice_preview": "voice_check",
    "final_watch": "final_check",
}

# Episode 1 lessons, encoded as defaults.
VOICE_CONFIG = REPO / "channel" / "voice" / "config.json"


def voice_config() -> dict:
    """Voice settings. Default: Kokoro 'am_adam' at 0.85 (owner default since 2026-12-06)."""
    cfg = json.loads(VOICE_CONFIG.read_text()) if VOICE_CONFIG.exists() else {}
    cfg.setdefault("engine", "kokoro")
    cfg.setdefault("kokoro", {}).update({k: v for k, v in {"voice": "am_adam", "speed": 0.85, "lang": "en-us",
                                                          "model_dir": "~/.cache/kokoro"}.items()
                                         if k not in cfg["kokoro"]})
    cfg.setdefault("chatterbox", {"exaggeration": 0.8, "cfg_weight": 0.5, "temperature": 0.8})
    return cfg
PAUSES = {"default": 0.35, "question": 0.8, "chapter_end": 1.4, "final": 1.5}
VIDEO = {"width": 1920, "height": 1080, "fps": 30}
# Vertical 9:16 Shorts: set YT_VIDEO_SIZE=1080x1920 (render_scenes.py --vertical does this).
if os.environ.get("YT_VIDEO_SIZE"):
    VIDEO["width"], VIDEO["height"] = (int(v) for v in os.environ["YT_VIDEO_SIZE"].lower().split("x"))
STYLE = {"bg": "#F7F4EC", "ink": "#222222", "accent": "#FF7A1A", "muted": "#8A8A8A"}


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def episode_dir(slug_or_path: str) -> Path:
    p = Path(slug_or_path)
    if p.is_dir():
        return p.resolve()
    p = EPISODES / slug_or_path
    if not p.is_dir():
        sys.exit(f"episode not found: {slug_or_path}")
    return p.resolve()


def load_json(path: Path, default=None):
    if not path.exists():
        return default
    return json.loads(path.read_text())


def save_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
    tmp.replace(path)


def load_state(ep: Path) -> dict:
    return load_json(ep / "state.json", {})


def save_state(ep: Path, state: dict) -> None:
    state["updated"] = now()
    save_json(ep / "state.json", state)


def log_event(ep: Path, msg: str) -> None:
    state = load_state(ep)
    state.setdefault("log", []).append({"t": now(), "msg": msg})
    save_state(ep, state)


# Vertical 9:16 Short flag. state.json "vertical": true/false is set by new_episode.py
# (--vertical, or a topic that says vertical/short) or `state.py EP set vertical true`.
VERTICAL_TOPIC = re.compile(r"\bvertical\b|#?\bshorts\b|\(\s*short\s*\)|\bshort\s*\)?\s*$", re.I)


def topic_says_vertical(topic: str) -> bool:
    return bool(VERTICAL_TOPIC.search(topic or ""))


def is_vertical(ep: Path) -> bool | None:
    """state.json "vertical" if set; else guess from the topic (episodes made before the flag); else None."""
    st = load_state(ep)
    if "vertical" in st:
        return bool(st["vertical"])
    if topic_says_vertical(st.get("topic", "")):
        return True
    return None


# Short length guard (Ep 6: 130 words -> 57.5 s; Ep 7: 115 words -> 48.5 s).
# Predicted length = lead-in 0.5 + speech + sum(pause_after); before voicing, speech ~ words / 2.8
# (am_adam 0.85 measured 2.7-3.0 words/s in Ep 4-7; 2.8 errs long).
SHORT_MAX_SECONDS = 55.0
SHORT_MAX_WORDS = 115
SPEECH_WPS_ESTIMATE = 2.8
LEAD_IN = 0.5
# (Ep 9) Long words make long speech: Ep 9 had 113 words like Ep 8 but 170 syllables (vs 151) and ran 2.5 s longer.
# am_adam 0.85 runs a steady ~4.0-4.2 syllables/s, so speech ~ max(words / 2.8, syllables / 4.0).
SPEECH_SPS_ESTIMATE = 4.0
SYLLABLES_PER_WORD_WARN = 1.45   # Ep 7/8: 1.32-1.34, Ep 9: 1.50
HOOK_MAX_SECONDS = 12.0          # p001 on screen = lead-in + speech + pause_after (channel/hook-examples.md)


def syllables(text: str) -> int:
    """Vowel-group syllable count (a silent final 'e' is dropped, '-le'/'-ee' kept); hyphenated words count per part.
    Rough, but it gives 152/151/170 for Ep 7/8/9, which matches their speech times at ~4 syllables/s."""
    n = 0
    for w in re.split(r"[\s\-]+", text):
        w = re.sub(r"[^a-z]", "", w.lower())
        if not w:
            continue
        k = len(re.findall(r"[aeiouy]+", w))
        if w.endswith("e") and not w.endswith(("le", "ee")) and k > 1:
            k -= 1
        n += max(1, k)
    return n


def speech_estimate(text: str) -> tuple[float, int, int]:
    """(seconds, words, syllables) for am_adam 0.85 before voicing: the higher of words/2.8 and syllables/4.0."""
    words, syl = len(text.split()), syllables(text)
    return max(words / SPEECH_WPS_ESTIMATE, syl / SPEECH_SPS_ESTIMATE), words, syl


def video_size(path: Path) -> tuple[int, int] | None:
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                          "-of", "csv=p=0", str(path)], capture_output=True, text=True).stdout.strip().split(",")
    try:
        return int(out[0]), int(out[1])
    except (ValueError, IndexError):
        return None


def load_script(ep: Path) -> dict:
    data = load_json(ep / "script.json")
    if data is None:
        sys.exit("script.json missing: run pipeline/prep_script.py first")
    return data


def voice_path(ep: Path, pid: str) -> Path:
    return ep / "work" / "voice" / f"{pid}.wav"


def ffprobe_duration(path: Path) -> float:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
        capture_output=True, text=True, check=True,
    ).stdout.strip()
    return float(out)


def stream_duration(path: Path, kind: str) -> float | None:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", f"{kind}:0", "-show_entries",
         "stream=duration", "-of", "csv=p=0", str(path)],
        capture_output=True, text=True,
    ).stdout.strip()
    try:
        return float(out)
    except ValueError:
        return None


def run(cmd: list[str], **kw) -> subprocess.CompletedProcess:
    print("+", " ".join(str(c) for c in cmd), flush=True)
    return subprocess.run([str(c) for c in cmd], check=True, **kw)


def fmt_ts(sec: float) -> str:
    """YouTube chapter timestamp (m:ss or h:mm:ss)."""
    sec = int(round(sec))
    h, rem = divmod(sec, 3600)
    m, s = divmod(rem, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def srt_ts(sec: float) -> str:
    ms = int(round(sec * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def find_voice_sample() -> Path | None:
    for ext in ("wav", "mp3", "m4a", "flac"):
        hits = sorted(VOICE_SAMPLE_DIR.glob(f"*.{ext}"))
        if hits:
            return hits[0]
    return None
