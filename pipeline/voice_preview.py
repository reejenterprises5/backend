#!/usr/bin/env python3
"""Make the voice preview the owner listens to (step 4 gate).

Default: a ~30 s tone sample (the hook, then lines from the middle) followed by
EVERY line that contains a proper name, so the owner hears each name as spoken.
Claude cannot hear audio; Whisper missed "Elisha" -> "Alicia" in Episode 3
because one wrong word in a long line is under the error threshold.

    python3 pipeline/voice_preview.py EP                     # tone sample + name lines
    python3 pipeline/voice_preview.py EP --lines p001 p006   # exactly these lines, in this order
    python3 pipeline/voice_preview.py EP --no-names          # tone sample only

Output: work/voice/preview.mp3, plus a printed list of what plays when (give it
to the owner with the file).
"""
import argparse
import re
import tempfile
from pathlib import Path

from common import episode_dir, ffprobe_duration, fmt_ts, load_script, run, voice_path

# Capitalised words that are not names (or not worth the owner's time).
NOT_NAMES = set("""I I'm I've I'd I'll OK Mr Mrs Ms Dr Saint January February March April May June July
August September October November December Monday Tuesday Wednesday Thursday Friday Saturday Sunday""".split())
TOKEN = re.compile(r"[A-Za-z][\w'’-]*|[.?!:\"“”]")


def _tokens(text):
    """(word, starts_sentence) pairs; punctuation that ends a sentence or opens a quote resets."""
    start = True
    for t in TOKEN.findall(text):
        if t in '.?!:"“”':
            start = True
            continue
        yield t, start
        start = False


def _is_cap(word):
    return bool(re.fullmatch(r"[A-Z][a-z][\w'’-]*", word)) and word not in NOT_NAMES


def find_names(paragraphs) -> dict[str, list[str]]:
    """paragraph id -> proper names in it. A capitalised word mid-sentence is a name; a capitalised word
    at the start of a sentence counts only if it ends a mid-sentence name elsewhere ("Otis" from
    "Elisha Otis" yes; "New" from "New York" no - "New car, new ropes.")."""
    known = set()
    for p in paragraphs:
        prev = None
        for w, st in list(_tokens(p["tts_text"])) + [("", True)]:
            cap = _is_cap(w) and not st
            if prev and not cap:
                known.add(prev)
            prev = re.sub(r"['’]s$", "", w) if cap else None
    out = {}
    for p in paragraphs:
        names, cur = [], []
        for w, st in list(_tokens(p["tts_text"])) + [("", True)]:
            base = re.sub(r"['’]s$", "", w)
            if _is_cap(w) and (not st or base in known):
                if st and cur:
                    names.append(" ".join(cur)); cur = []
                cur.append(base)
            elif cur:
                names.append(" ".join(cur)); cur = []
        if names:
            out[p["id"]] = list(dict.fromkeys(names))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("episode")
    ap.add_argument("--seconds", type=float, default=30, help="length of the tone sample")
    ap.add_argument("--lines", nargs="+", help="exact paragraph ids to use, in order (no automatic picks)")
    ap.add_argument("--no-names", action="store_true", help="tone sample only (skip the name lines)")
    a = ap.parse_args()
    ep = episode_dir(a.episode)
    paras = load_script(ep)["paragraphs"]
    by_id = {p["id"]: p for p in paras}
    names = find_names(paras)

    if a.lines:
        unknown = [i for i in a.lines if i not in by_id]
        if unknown:
            raise SystemExit(f"unknown paragraph ids: {unknown}")
        ids = list(dict.fromkeys(a.lines))
    else:
        ids, total = [], 0.0
        for p in paras[:2] + paras[len(paras) // 2:]:  # hook, then middle onwards
            f = voice_path(ep, p["id"])
            if f.exists() and p["id"] not in ids:
                ids.append(p["id"]); total += ffprobe_duration(f)
                if total >= a.seconds:
                    break
        if not a.no_names:
            ids += [pid for pid in names if pid not in ids]

    picked, plan, t = [], [], 0.0
    for pid in ids:
        f = voice_path(ep, pid)
        if not f.exists():
            print(f"WARN {pid}: no voice file - skipped")
            continue
        picked.append(f)
        plan.append((t, pid, names.get(pid, [])))
        t += ffprobe_duration(f)
    if not picked:
        raise SystemExit("no voice files to preview")
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as lst:
        for f in picked:
            lst.write(f"file '{f}'\n")
    out = ep / "work" / "voice" / "preview.mp3"
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst.name,
         "-af", "apad=pad_dur=0.4", "-t", f"{t + 0.4:.2f}", "-b:a", "160k", out])
    Path(lst.name).unlink()
    print(f"preview {fmt_ts(t)} ({len(picked)} lines):")
    for start, pid, nm in plan:
        print(f"  {fmt_ts(start)}  {pid}" + (f"  names: {', '.join(nm)}" if nm else ""))
    missed = [pid for pid in names if pid not in ids]
    if missed:
        print("WARN lines with names NOT in this preview:", " ".join(missed))
    print(out)


if __name__ == "__main__":
    main()
