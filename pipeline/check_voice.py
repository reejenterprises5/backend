#!/usr/bin/env python3
"""Step 4: transcribe every voice line back and compare it to the script.

Writes work/voice/qa.json and prints the ids that need regenerating.
Short lines ("They spin.") are checked strictly: any word slip fails them.

    python3 pipeline/check_voice.py EP [--only p004 p017] [--model small]
"""
import argparse
import difflib
import re
import sys
import wave

from prep_script import tts_text
from common import (episode_dir, episode_voice, load_json, load_script, log_event, save_json, voice_label, voice_path,
                    voices_in_folder)


def norm(s: str) -> list[str]:
    s = s.lower().replace("-", " ")
    s = re.sub(r"[^a-z0-9' ]+", " ", s)
    return s.split()


def wav_seconds(path) -> float:
    with wave.open(str(path)) as w:
        return w.getnframes() / w.getframerate()


def load_16k(path):
    """Decode with ffmpeg (avoids PyAV version clashes inside faster-whisper)."""
    import subprocess
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "s16le", "-ac", "1", "-ar", "16000", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("episode")
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--model", default="small")
    ap.add_argument("--max-error", type=float, default=0.08, help="word error ratio allowed on normal lines")
    a = ap.parse_args()

    ep = episode_dir(a.episode)
    script = load_script(ep)
    active = episode_voice(ep)
    print("expected voice:", voice_label(active))
    wrong = {pid: v for pid, v in voices_in_folder(ep).items() if v not in (active["voice"], "chatterbox")
             and (not a.only or pid in a.only)}
    if wrong:
        print(f"FAIL voice mismatch: {len(wrong)} clips are not '{active['voice']}': "
              + ", ".join(f"{k}={v}" for k, v in sorted(wrong.items())[:12]))
        print("REGENERATE:", " ".join(sorted(wrong)))
        sys.exit(2)
    from faster_whisper import WhisperModel
    model = WhisperModel(a.model, device="cpu", compute_type="int8", cpu_threads=4)

    qa_path = ep / "work" / "voice" / "qa.json"
    results = load_json(qa_path, {})
    bad = []
    for p in script["paragraphs"]:
        if a.only and p["id"] not in a.only:
            continue
        path = voice_path(ep, p["id"])
        if not path.exists():
            results[p["id"]] = {"ok": False, "reason": "missing"}; bad.append(p["id"]); continue
        segs, _ = model.transcribe(load_16k(path), language="en", beam_size=5)
        heard = " ".join(s.text for s in segs).strip()
        want, got = norm(p["tts_text"]), norm(tts_text(heard))  # Whisper writes digits
        ratio = difflib.SequenceMatcher(None, want, got).ratio()
        err = 1 - ratio
        dur = wav_seconds(path)
        wps = len(want) / dur if dur else 0
        reasons = []
        short = len(want) <= 4
        if short and want != got:
            reasons.append("short line mismatch")
        elif err > a.max_error:
            reasons.append(f"word error {err:.0%}")
        if dur and (wps > 4.2 or wps < 1.2):
            reasons.append(f"odd pace {wps:.1f} words/s (rushed, dragged or garbled)")
        if dur > 3 and len(want) <= 4:
            reasons.append("short line is too long - probably extra sounds")
        ok = not reasons
        results[p["id"]] = {"ok": ok, "expected": p["tts_text"], "heard": heard, "error": round(err, 3),
                            "seconds": round(dur, 2), "reasons": reasons}
        print(f"{p['id']} {'OK ' if ok else 'BAD'} {err:5.1%} {dur:5.1f}s  {'; '.join(reasons)}")
        if not ok:
            bad.append(p["id"])
    save_json(qa_path, results)
    log_event(ep, f"check_voice: {len(bad)} lines need regenerating")
    if bad:
        print("REGENERATE:", " ".join(bad))
        sys.exit(2)
    print("all lines pass")


if __name__ == "__main__":
    main()
