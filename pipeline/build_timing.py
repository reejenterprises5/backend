#!/usr/bin/env python3
"""Build work/timing.json from the FINAL approved voice files.

Lesson from Episode 1: visuals must be timed to the final voice, never a
placeholder. Run this only after the voice check passes and the owner approved
the preview. Every scene is then rendered to exactly its segment length.
"""
import argparse
import sys

from common import episode_dir, record_wpm, ffprobe_duration, fmt_ts, load_script, log_event, save_json, voice_path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("episode")
    ap.add_argument("--lead-in", type=float, default=0.5, help="silence before the first line")
    a = ap.parse_args()
    ep = episode_dir(a.episode)
    script = load_script(ep)
    t = a.lead_in
    segs, chapters, last_ch = [], [], None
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
        segs.append({"id": p["id"], "start": round(start, 3), "speech_start": round(speech_start, 3),
                     "speech": round(speech, 3), "end": round(end, 3), "duration": round(end - start, 3)})
        t = end
    save_json(ep / "work" / "timing.json", {"total": round(t, 3), "lead_in": a.lead_in,
                                            "segments": segs, "chapters": chapters})
    print(f"{len(segs)} segments, total {fmt_ts(t)} ({t:.1f}s), {len(chapters)} chapters")
    wpm = record_wpm(ep)
    if wpm:
        print(f"measured speech rate: {wpm} words/min this episode (saved in channel/voice/wpm.json; planning uses the rolling average)")
    log_event(ep, f"timing built: {t:.1f}s")


if __name__ == "__main__":
    main()
