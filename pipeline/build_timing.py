#!/usr/bin/env python3
"""Build work/timing.json from the FINAL approved voice files.

Lesson from Episode 1: visuals must be timed to the final voice, never a
placeholder. Run this only after the voice check passes and the owner approved
the preview. Every scene is then rendered to exactly its segment length.

Per-word times: if work/voice/qa.json (check_voice.py) has Whisper `word_starts`
for a line AND they belong to the current voice file (same text, same length),
they are copied as segment "words" (seconds from speech_start; one per word of
tts_text + the line end). render_scenes.py uses them for "word:N" cues and falls
back to an even spread when they are missing.
"""
import argparse
import sys

from common import episode_dir, ffprobe_duration, fmt_ts, load_json, load_script, log_event, save_json, voice_path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("episode")
    ap.add_argument("--lead-in", type=float, default=0.5, help="silence before the first line")
    a = ap.parse_args()
    ep = episode_dir(a.episode)
    script = load_script(ep)
    t = a.lead_in
    qa = load_json(ep / "work" / "voice" / "qa.json", {}) or {}
    segs, chapters, last_ch, with_words = [], [], None, 0
    for i, p in enumerate(script["paragraphs"]):
        f = voice_path(ep, p["id"])
        if not f.exists():
            sys.exit(f"missing voice for {p['id']}")
        speech = ffprobe_duration(f)
        start = t if i else 0.0  # first scene also covers the lead-in
        speech_start = t
        end = t + speech + p["pause_after"]
        if p["chapter"] != last_ch:
            chapters.append({"title": p["chapter"], "start": round(start, 3)})
            last_ch = p["chapter"]
        seg = {"id": p["id"], "start": round(start, 3), "speech_start": round(speech_start, 3),
               "speech": round(speech, 3), "end": round(end, 3), "duration": round(end - start, 3)}
        q = qa.get(p["id"]) or {}
        ws = q.get("word_starts")
        if (ws and q.get("expected") == p["tts_text"] and len(ws) == len(p["tts_text"].split()) + 1
                and abs(q.get("seconds", -1) - speech) < 0.03):
            seg["words"] = ws
            with_words += 1
        segs.append(seg)
        t = end
    save_json(ep / "work" / "timing.json", {"total": round(t, 3), "lead_in": a.lead_in,
                                            "segments": segs, "chapters": chapters})
    print(f"{len(segs)} segments, total {fmt_ts(t)} ({t:.1f}s), {len(chapters)} chapters, "
          f"{with_words} with Whisper word times (others: word:N spread evenly)")
    log_event(ep, f"timing built: {t:.1f}s")


if __name__ == "__main__":
    main()
