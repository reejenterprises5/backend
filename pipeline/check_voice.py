#!/usr/bin/env python3
"""Step 4: transcribe every voice line back and compare it to the script.

Writes work/voice/qa.json and prints the ids that need regenerating.
Short lines ("They spin.") are checked strictly: any word slip fails them.

Also stored per line (ep13 lessons):
  word_starts  start time (s, from the start of the wav) of every word of tts_text, from Whisper word
               timestamps aligned to the script (gaps interpolated) + the line end. build_timing.py copies
               them into timing.json so "word:N" cues land on the real word.
  warnings     WARN only (never fails a line): a comma / sentence break in the script that is missing in
               the transcript - Whisper often drops it when the voice did not pause. Claude cannot hear
               audio: these tell the owner where to listen.

    python3 pipeline/check_voice.py EP [--only p004 p017] [--model small]
"""
import argparse
import difflib
import re
import sys
import wave

from prep_script import tts_text
from common import episode_dir, load_script, log_event, save_json, voice_path


def norm(s: str) -> list[str]:
    s = s.lower().replace("-", " ")
    s = re.sub(r"[^a-z0-9' ]+", " ", s)
    return s.split()


def tokens(words: list[str]) -> list[tuple[str, int]]:
    """Normalised sub-tokens with the index of the word they came from ("thirty-one" -> 2 tokens)."""
    return [(t, i) for i, w in enumerate(words) for t in norm(tts_text(w))]


def align(script_words: list[str], heard_words: list[str]) -> dict[int, int]:
    """script word index -> heard word index, for words that match after normalisation."""
    a, b = tokens(script_words), tokens(heard_words)
    sm = difflib.SequenceMatcher(None, [t for t, _ in a], [t for t, _ in b], autojunk=False)
    out = {}
    for blk in sm.get_matching_blocks():
        for k in range(blk.size):
            out.setdefault(a[blk.a + k][1], b[blk.b + k][1])
    return out


def word_starts(script_words, heard, dur) -> list[float]:
    """Start time of each script word (+ the end of the line as the last entry). Unmatched words are
    interpolated between their matched neighbours."""
    m = align(script_words, [w for w, _, _ in heard])
    n = len(script_words)
    anchors = {i: heard[j][1] for i, j in m.items()}
    anchors.setdefault(0, 0.0)
    anchors[n] = dur
    known = sorted(anchors)
    out = []
    for i in range(n + 1):
        if i in anchors:
            out.append(anchors[i]); continue
        lo = max(k for k in known if k < i)
        hi = min(k for k in known if k > i)
        out.append(anchors[lo] + (anchors[hi] - anchors[lo]) * (i - lo) / (hi - lo))
    for i in range(1, len(out)):   # keep monotonic
        out[i] = max(out[i], out[i - 1])
    return [round(t, 3) for t in out]


BREAK = re.compile(r"[,.;:?!\u2014-]+[\"')]*$")


def pause_warnings(script_words, heard) -> list[str]:
    """Script words followed by a comma/sentence break whose transcript twin has no punctuation."""
    m = align(script_words, [w for w, _, _ in heard])
    warns = []
    for i, w in enumerate(script_words[:-1]):
        if not BREAK.search(w) or i not in m:
            continue
        j = m[i]
        hw, _, he = heard[j]
        if BREAK.search(hw.strip()):
            continue
        gap = heard[j + 1][1] - he if j + 1 < len(heard) else None
        kind = "comma" if w.rstrip("\"')").endswith(",") else "sentence break"
        warns.append(f"{kind} after '{w.rstrip(',.;:?!')}' not in transcript"
                     + (f" (Whisper word gap {gap:.2f} s)" if gap is not None else "") + f" - listen at {he:.1f} s")
    return warns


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
    from faster_whisper import WhisperModel
    model = WhisperModel(a.model, device="cpu", compute_type="int8", cpu_threads=4)

    qa_path = ep / "work" / "voice" / "qa.json"
    import json
    results = json.loads(qa_path.read_text()) if qa_path.exists() else {}
    bad, n_warn = [], 0
    for p in script["paragraphs"]:
        if a.only and p["id"] not in a.only:
            continue
        path = voice_path(ep, p["id"])
        if not path.exists():
            results[p["id"]] = {"ok": False, "reason": "missing"}; bad.append(p["id"]); continue
        segs, _ = model.transcribe(load_16k(path), language="en", beam_size=5, word_timestamps=True)
        segs = list(segs)
        heard = " ".join(s.text for s in segs).strip()
        heard_words = [(w.word.strip(), w.start, w.end) for s in segs for w in (s.words or []) if w.word.strip()]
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
        sw = p["tts_text"].split()
        warns = pause_warnings(sw, heard_words) if heard_words else []
        results[p["id"]] = {"ok": ok, "expected": p["tts_text"], "heard": heard, "error": round(err, 3),
                            "seconds": round(dur, 3), "reasons": reasons, "warnings": warns,
                            "word_starts": word_starts(sw, heard_words, dur) if heard_words else None}
        print(f"{p['id']} {'OK ' if ok else 'BAD'} {err:5.1%} {dur:5.1f}s  {'; '.join(reasons)}")
        for w in warns:
            print(f"     WARN {w}")
        n_warn += len(warns)
        if not ok:
            bad.append(p["id"])
    save_json(qa_path, results)
    log_event(ep, f"check_voice: {len(bad)} lines need regenerating, {n_warn} pause warnings")
    if n_warn:
        print(f"{n_warn} pause warnings (not failures): ask the owner to listen at those spots in the preview/final")
    if bad:
        print("REGENERATE:", " ".join(bad))
        sys.exit(2)
    print("all lines pass")


if __name__ == "__main__":
    main()
