#!/usr/bin/env python3
"""Make the voice preview the owner listens to (step 4 gate).

Default lines: the hook (first line) plus the lines most likely to go wrong -
the most number-heavy, the most name-heavy (capitalised words) and the longest -
so the owner hears the risky lines BEFORE approving the voice. Choose lines by hand with --lines.

    python3 pipeline/voice_preview.py EP                    # hook + risky lines
    python3 pipeline/voice_preview.py EP --lines p003,p017  # exactly these, in this order
Output: work/voice/preview.mp3 (plus the list of lines used on stdout)
"""
import argparse
import re
import tempfile
from pathlib import Path

from common import episode_dir, episode_voice, ffprobe_duration, load_script, run, voice_label, voice_path, voices_in_folder


def risky_lines(paras):
    """Ids in priority order: hook, number-heavy, name-heavy, longest (distinct, voiced lines only)."""
    def numbers(p):
        return len(re.findall(r"\d[\d,.]*%?", p["text"])) + sum(
            w in p["tts_text"].lower().split() for w in ("percent", "million", "billion", "thousand", "hundred", "point"))

    def names(p):
        ws = p["text"].split()
        return sum(1 for i, w in enumerate(ws) if i and w[:1].isupper() and not ws[i - 1].endswith((".", "?", "!")))

    order = [paras[0]]
    for key in (numbers, names, lambda p: len(p["tts_text"].split())):
        best = max((p for p in paras if p not in order), key=key, default=None)
        if best is not None and (key(best) > 0):
            order.append(best)
    return [p["id"] for p in order]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("episode")
    ap.add_argument("--lines", help="comma/space separated paragraph ids, e.g. p003,p017 (default: hook + risky lines)")
    ap.add_argument("--seconds", type=float, default=45, help="soft budget for the default selection (explicit --lines are never cut)")
    a = ap.parse_args()
    ep = episode_dir(a.episode)
    paras = load_script(ep)["paragraphs"]
    known = {p["id"] for p in paras}
    if a.lines:
        ids = [x for x in re.split(r"[,\s]+", a.lines) if x]
        bad = [x for x in ids if x not in known]
        if bad:
            raise SystemExit(f"unknown paragraph ids: {bad}")
    else:
        ids, total = [], 0.0
        for pid in risky_lines(paras):
            f = voice_path(ep, pid)
            if not f.exists():
                continue
            d = ffprobe_duration(f)
            if ids and total + d > a.seconds * 1.5:   # keep the preview short, but never drop the hook
                continue
            ids.append(pid); total += d + 0.4
        ids = [p["id"] for p in paras if p["id"] in ids]   # play in script order
    picked = [voice_path(ep, i) for i in ids if voice_path(ep, i).exists()]
    if not picked:
        raise SystemExit("no voice files for the chosen lines")
    act = episode_voice(ep)
    print("voice:", voice_label(act), "| lines:", " ".join(ids))
    odd = {k: v for k, v in voices_in_folder(ep).items() if v != act["voice"] and k in ids}
    if odd:
        print("WARN preview lines use another voice than the episode voice:", odd)
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as lst:
        for f in picked:
            lst.write(f"file '{f}'\n")
    out = ep / "work" / "voice" / "preview.mp3"
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst.name,
         "-af", "apad=pad_dur=0.4", "-b:a", "160k", out])
    Path(lst.name).unlink()
    print(out)


if __name__ == "__main__":
    main()
