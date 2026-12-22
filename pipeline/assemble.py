#!/usr/bin/env python3
"""Step 6: put scenes + voice together and produce every deliverable.

Outputs in final/:
    episode.mp4           subtitles burned in (ready to post)
    episode-no-subs.mp4   same video without burned-in subtitles
    captions.srt          separate captions file for YouTube
    chapters.txt          chapter timestamps for the description
    script.md             the approved script (kept with the final version)

Vertical Shorts (episode format "short_vertical", 1080x1920): same outputs, but
captions are shorter (2 lines of <= ~30 chars, split at sentence ends and commas) and are burned in the Shorts style
(dark #222 bold text, off-white outline - matches the reference) centred at y ~1400-1540 instead of the bottom.
Shorts also get: two-pass loudnorm (lands within +-1 LU of -14 LUFS; one pass gave -15.9 on ep13) and
caption lines that never end on an article/preposition ("out of" / "Earth's oceans" on ep13).
The burned-subtitle style actually used (font, size, colours read back from the ASS/force_style) is
printed as "subtitles: ..." and logged - quote that line in reports, do not guess colours.
Caption cue times (both formats): each cue starts on its first word's Whisper time (timing.json "words"),
ends at the next cue's start (last cue of a line: end of its last word). Lines without word times, or whose
words cannot be matched, fall back to the old spread by word count with a WARN (ep15: cues up to 1.34 s late).
`--cues-only DIR` writes just captions.srt (+ the Shorts .ass) to DIR - a quick, non-heavy caption check.

HEAVY JOB: run through pipeline/heavy.sh.
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

from common import (episode_dir, episode_format, fmt_ts, frame_size, load_json, load_script, log_event, run,
                    srt_ts, voice_path)

SR = 48000


def read_pcm(path: Path) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.int16)


PRE = "acompressor=threshold=-22dB:ratio=3:attack=5:release=80:makeup=1"  # tame peaks so +4 dB gain fits
LOUD = {"I": -14.0, "TP": -1.5, "LRA": 11.0}


def loudnorm_two_pass(src: Path, out: Path, pre_in: list) -> dict:
    """Measure, then normalise with the measured values (linear when the true-peak limit allows).
    Returns the first-pass measurement."""
    base = f"loudnorm=I={LOUD['I']}:TP={LOUD['TP']}:LRA={LOUD['LRA']}"
    err = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", *pre_in, "-i", str(src), "-af",
                          PRE + "," + base + ":print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
    m = json.loads(err[err.rindex("{"): err.rindex("}") + 1])
    # loudnorm falls back to dynamic mode (and undershoots, -15.6 on ep14) when the gain would break the
    # true-peak limit, so apply the gain ourselves and catch the peaks with a limiter.
    gain = LOUD["I"] - float(m["input_i"])
    ceil = 10 ** ((LOUD["TP"] - 0.5) / 20)
    second = f"{PRE},volume={gain:.2f}dB,alimiter=limit={ceil:.3f}:attack=3:release=50:level=disabled"
    run(["ffmpeg", "-y", "-v", "error", *pre_in, "-i", src, "-af", second, "-ar", SR, out])
    return m


def build_narration(ep, timing, out: Path, two_pass=False):
    total = int(round(timing["total"] * SR)) + SR
    track = np.zeros(total, dtype=np.int32)
    for seg in timing["segments"]:
        pcm = read_pcm(voice_path(ep, seg["id"])).astype(np.int32)
        s = int(round(seg["speech_start"] * SR))
        track[s:s + len(pcm)] += pcm[: max(0, total - s)]
    track = np.clip(track, -32768, 32767).astype(np.int16)[: int(round(timing["total"] * SR))]
    raw = out.with_suffix(".raw")
    raw.write_bytes(track.tobytes())
    if two_pass:   # Shorts: two-pass so the short clip lands on -14 LUFS (+-1 LU)
        m = loudnorm_two_pass(raw, out, ["-f", "s16le", "-ar", str(SR), "-ac", "1"])
        print(f"loudnorm 2-pass: input {m['input_i']} LUFS / {m['input_tp']} dBTP -> target {LOUD['I']} LUFS",
              flush=True)
    else:
        run(["ffmpeg", "-y", "-v", "error", "-f", "s16le", "-ar", SR, "-ac", 1, "-i", raw,
             "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", SR, out])
    raw.unlink()


# Words a caption line should not end on (they belong with the next word): articles, prepositions,
# conjunctions, possessives. "out" only counts in "out of".
WEAK_END = set("a an the of to in on at for from with by into onto about than as and or but nor "
               "my your our their its his her this that".split())
# Number words stay with their unit ("about three" | "percent" -> "three percent"); hyphenated forms
# ("twenty-three") and digits count too. Only without trailing punctuation (weak_end checks that first).
NUMBER_WORDS = set("one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen "
                   "sixteen seventeen eighteen nineteen twenty thirty forty fifty sixty seventy eighty ninety "
                   "hundred thousand million billion half quarter".split())


def is_number_word(lw: str) -> bool:
    return bool(re.fullmatch(r"\d[\d,.]*", lw)) or all(part in NUMBER_WORDS for part in lw.split("-"))


def weak_end(words: list, i: int) -> bool:
    """True if a line ending with words[i] would end on a weak word (punctuation after it = a natural break)."""
    w = words[i]
    if not w or w[-1] in ",.;:?!":
        return False
    lw = w.lower().strip("\"'")
    nxt = words[i + 1].lower() if i + 1 < len(words) else ""
    return lw in WEAK_END or is_number_word(lw) or (lw == "out" and nxt.startswith("of"))


def split_line(line: str, avoid_weak=False, line_chars=42) -> str:
    """Two balanced lines. With avoid_weak, never end the first line on a weak word if a cut that keeps
    both lines within line_chars + 4 exists."""
    mid = len(line) // 2
    cuts = sorted((i for i, ch in enumerate(line) if ch == " "), key=lambda i: abs(i - mid))
    cut = cuts[0]
    if avoid_weak:
        words = line.split(" ")
        for c in cuts:
            k = line[:c].count(" ")          # index of the last word on line 1
            if not weak_end(words, k) and max(c, len(line) - c - 1) <= line_chars + 4:
                cut = c
                break
    return line[:cut] + "\n" + line[cut + 1:]


def chunk_words(words: list, max_chars=84, line_chars=42, comma_break=None, sentence_min=30, avoid_weak=False):
    """Group a line's words into cues (the grouping rules; timing is done by cues_for)."""
    chunks, cur = [], []
    for i, w in enumerate(words):
        if cur and (len(" ".join(cur + [w])) > max_chars or re.search(r"[.?!]$", cur[-1]) and len(" ".join(cur)) > sentence_min
                    or comma_break and cur[-1].endswith(",") and len(" ".join(cur)) >= comma_break):
            carry = []
            while avoid_weak and len(cur) > 1 and weak_end(words, i - 1 - len(carry)):
                carry.insert(0, cur.pop())   # "...water out of" | "Earth's" -> "...water" | "out of Earth's"
            chunks.append(cur); cur = carry
        cur.append(w)
    if cur:
        chunks.append(cur)
    return chunks


def word_cue_starts(chunks, word_times, spoken: str, dur: float):
    """Cue (start, end) offsets from the line's Whisper word times, or (None, reason).

    word_times = timing.json "words": start of every word of `spoken` (tts_text) + the line end, seconds from
    speech_start. Display words are matched to spoken words by sequence alignment after normalisation
    (case, punctuation, "46" -> "forty six"), so text/tts_text differences do not shift the cues."""
    from check_voice import align        # same normalisation + alignment the voice QA used for word_starts
    sw = spoken.split()
    if not word_times or len(word_times) != len(sw) + 1:
        return None, "no word times" if not word_times else f"{len(word_times)} word times for {len(sw)} words"
    if any(b < a for a, b in zip(word_times, word_times[1:])) or word_times[0] < 0 or word_times[-1] > dur + 0.1:
        return None, "word times not increasing / outside the line"
    disp = [w for c in chunks for w in c]
    m = align(disp, sw)
    out, i = [], 0
    for c in chunks:
        j0, j1 = m.get(i), m.get(i + len(c) - 1)
        if j0 is None:
            return None, f"cue word '{c[0]}' not matched to the spoken text"
        end_j = (j1 + 1) if j1 is not None else None
        out.append([word_times[j0], word_times[end_j] if end_j is not None else None])
        i += len(c)
    for k in range(len(out)):            # end = start of the next cue; last cue = end of its last word
        if k + 1 < len(out):
            out[k][1] = out[k + 1][0]
        elif out[k][1] is None:
            out[k][1] = word_times[-1]
        if out[k][1] <= out[k][0]:
            return None, f"cue {k + 1} has no duration in the word times"
    return out, None


def cues_for(text: str, start: float, dur: float, max_chars=84, line_chars=42, comma_break=None, sentence_min=30,
             avoid_weak=False, word_times=None, spoken=None, label=""):
    """(start, end, text) cues for one line. With Whisper word times (timing.json "words") each cue starts on
    its first word; otherwise (or if the words cannot be matched) the old character-count spread + a WARN."""
    chunks = chunk_words(text.split(), max_chars, line_chars, comma_break, sentence_min, avoid_weak)
    times, why = word_cue_starts(chunks, word_times, spoken or text, dur)
    if times is None:
        print(f"WARN captions {label}: {why} - cue times spread by word count (may drift from the speech)")
        total = sum(len(c) for c in chunks) or 1
        times, t = [], start            # absolute times, computed exactly as before this change
        for c in chunks:
            d = dur * len(c) / total
            times.append((t, t + d)); t += d
    else:
        times = [(round(start + a, 3), round(start + b, 3)) for a, b in times]
    if avoid_weak:   # Shorts: fold a lone short word ("ground.", 0.7 s on ep16) into the previous cue if it fits
        k = 1
        while k < len(chunks):
            c, (a, b) = chunks[k], times[k]
            if len(c) == 1 and b - a < 1.0 and len(" ".join(chunks[k - 1] + c)) <= max_chars + 6:
                chunks[k - 1] = chunks[k - 1] + c
                times[k - 1] = (times[k - 1][0], b)
                del chunks[k], times[k]
            else:
                k += 1
    out = []
    for c, (a, b) in zip(chunks, times):
        line = " ".join(c)
        if len(line) > line_chars:  # break into two balanced lines
            line = split_line(line, avoid_weak, line_chars)
        out.append((a, b, line))
    return out


def build_cues(script, timing, vertical: bool) -> list:
    """All caption cues of the episode - the SAME list feeds captions.srt and the burned-in .ass/.srt."""
    by_id = {p["id"]: p for p in script["paragraphs"]}
    lim = dict(max_chars=V_CUE_CHARS, line_chars=V_LINE_CHARS, comma_break=20, sentence_min=10,
               avoid_weak=True) if vertical else {}
    cues = []
    for seg in timing["segments"]:
        p = by_id[seg["id"]]
        cues += cues_for(p["text"], seg["speech_start"], seg["speech"], word_times=seg.get("words"),
                         spoken=p.get("tts_text") or p["text"], label=seg["id"], **lim)
    return cues


def write_srt(cues, path: Path):
    lines = []
    for n, (s, e, txt) in enumerate(cues, 1):
        lines += [str(n), f"{srt_ts(s)} --> {srt_ts(e)}", txt, ""]
    path.write_text("\n".join(lines))


# Shorts subtitle style (owner reference 2026-12-18): dark #222 bold text, off-white #F7F4EC outline,
# bottom of the text block at y = 1920 - V_SUB_MARGIN_V (~1540), so 2 lines fill ~1400-1540.
V_SUB = {"font": "Inter", "size": 58, "outline": 5, "shadow": 2, "margin_v": 380, "margin_lr": 90,
         "primary": "&H00222222", "outline_colour": "&H00ECF4F7", "back": "&H78000000"}
# --light-subs: white text, dark outline, for one-off Shorts with dark pictures (Ep17 3D space look, owner OK).
V_SUB_LIGHT = {"primary": "&H00FFFFFF", "outline_colour": "&H00141414"}
V_CUE_CHARS, V_LINE_CHARS = 56, 30   # ~22 px/char at size 58 -> a 30-char line is ~670 px wide


def ass_ts(sec: float) -> str:
    cs = int(round(sec * 100))
    h, cs = divmod(cs, 360000)
    m, cs = divmod(cs, 6000)
    s, cs = divmod(cs, 100)
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def ass_colour(c: str) -> str:
    """ASS &HAABBGGRR -> #RRGGBB (alpha dropped)."""
    h = c.strip().lstrip("&Hh").rstrip("&").rjust(8, "0")
    return f"#{h[6:8]}{h[4:6]}{h[2:4]}".upper()


def describe_ass_style(path: Path) -> str:
    """Read the Style line back from the .ass that was burned in (ground truth for reports)."""
    lines = path.read_text().splitlines()
    fmt = next(l for l in lines if l.startswith("Format:") and "PrimaryColour" in l)
    keys = [k.strip() for k in fmt.split(":", 1)[1].split(",")]
    st = dict(zip(keys, (v.strip() for v in next(l for l in lines if l.startswith("Style:")).split(":", 1)[1]
                         .split(","))))
    play_h = next((int(l.split(":")[1]) for l in lines if l.startswith("PlayResY:")), 0)
    bottom = play_h - int(st["MarginV"]) if play_h else None
    return (f"{st['Fontname']} {st['Fontsize']} px {'bold ' if st['Bold'] == '-1' else ''}"
            f"text {ass_colour(st['PrimaryColour'])}, outline {ass_colour(st['OutlineColour'])} {st['Outline']} px, "
            f"shadow {st['Shadow']}" + (f", text bottom at y {bottom}" if bottom else "") + f" (from {path.name})")


def describe_force_style(style: str) -> str:
    st = dict(kv.split("=", 1) for kv in style.split(","))
    return (f"{st.get('FontName')} {st.get('FontSize')} (libass scale) {'bold ' if st.get('Bold') == '1' else ''}"
            f"text {ass_colour(st['PrimaryColour'])}, outline {ass_colour(st['OutlineColour'])} {st.get('Outline')}"
            f", MarginV {st.get('MarginV')} (from the force_style used)")


def write_ass(cues, path: Path, w: int, h: int):
    v = V_SUB
    head = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {w}", f"PlayResY: {h}", "WrapStyle: 2",
            "ScaledBorderAndShadow: yes", "", "[V4+ Styles]",
            "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, "
            "Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, "
            "MarginL, MarginR, MarginV, Encoding",
            f"Style: Short,{v['font']},{v['size']},{v['primary']},{v['primary']},{v['outline_colour']},{v['back']},"
            f"-1,0,0,0,100,100,0,0,1,{v['outline']},{v['shadow']},2,{v['margin_lr']},{v['margin_lr']},"
            f"{v['margin_v']},1", "", "[Events]",
            "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    body = [f"Dialogue: 0,{ass_ts(s)},{ass_ts(e)},Short,,0,0,0,,{txt.replace(chr(10), chr(92) + 'N')}"
            for s, e, txt in cues]
    path.write_text("\n".join(head + body) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("episode")
    ap.add_argument("--skip-burn", action="store_true")
    ap.add_argument("--cues-only", metavar="DIR", help="only write captions.srt (+ subs-vertical.ass for Shorts) "
                    "to DIR and print the cue times - no audio/video work, not a heavy job")
    ap.add_argument("--light-subs", action="store_true", help="Shorts only: white text with a dark outline, for "
                    "dark pictures (default stays the channel's dark text with a light outline)")
    a = ap.parse_args()
    ep = episode_dir(a.episode)
    if a.light_subs:
        if episode_format(ep) != "short_vertical":
            sys.exit("--light-subs is only for short_vertical episodes")
        V_SUB.update(V_SUB_LIGHT)
    vertical = episode_format(ep) == "short_vertical"
    script = load_script(ep)
    timing = load_json(ep / "work" / "timing.json")
    renders, final = ep / "work" / "renders", ep / "final"
    if a.cues_only:
        out = Path(a.cues_only); out.mkdir(parents=True, exist_ok=True)
        cues = build_cues(script, timing, vertical)
        write_srt(cues, out / "captions.srt")
        if vertical:
            write_ass(cues, out / "subs-vertical.ass", *frame_size(ep))
        for s, e, txt in cues:
            print(f"{s:7.2f} {e:7.2f}  {txt!r}")
        print("cues written to", out)
        return
    final.mkdir(exist_ok=True)

    scene_files = [renders / "scenes" / f"{s['id']}.mp4" for s in timing["segments"]]
    missing = [f.name for f in scene_files if not f.exists()]
    if missing:
        sys.exit(f"missing scene renders: {missing[:10]}")

    # 1. narration with the pauses baked in
    narration = renders / "narration.wav"
    build_narration(ep, timing, narration, two_pass=vertical)

    # 2. picture: concat scenes (all same codec/size/fps -> stream copy)
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as lst:
        for f in scene_files:
            lst.write(f"file '{f}'\n")
    picture = renders / "picture.mp4"
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst.name, "-c", "copy", picture])
    Path(lst.name).unlink()

    # 3. captions (cue times from the Whisper word times when timing.json has them)
    cues = build_cues(script, timing, vertical)
    srt = final / "captions.srt"
    write_srt(cues, srt)

    # 4. clean version
    clean = final / "episode-no-subs.mp4"
    run(["ffmpeg", "-y", "-v", "error", "-i", picture, "-i", narration, "-map", "0:v", "-map", "1:a",
         "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", clean])

    # 5. burned-in subtitles
    if not a.skip_burn:
        style = ("FontName=Inter,FontSize=13,Bold=1,PrimaryColour=&H00222222,OutlineColour=&H00ECF4F7,"
                 "BorderStyle=1,Outline=2,Shadow=0,MarginV=22,Alignment=2")
        srt_esc = str(srt).replace("\\", "/").replace(":", "\\:").replace("'", "\\'")
        vf = f"subtitles='{srt_esc}':force_style='{style}'"
        sub_desc = describe_force_style(style)
        if vertical:  # ASS with the real frame size as PlayRes -> exact pixel position/size, no squashing
            ass = renders / "subs-vertical.ass"
            write_ass(cues, ass, *frame_size(ep))
            ass_esc = str(ass).replace("\\", "/").replace(":", "\\:").replace("'", "\\'")
            vf = f"ass='{ass_esc}'"
            sub_desc = describe_ass_style(ass)
        run(["ffmpeg", "-y", "-v", "error", "-i", clean, "-vf", vf,
             "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-threads", "4", "-c:a", "copy",
             "-movflags", "+faststart", final / "episode.mp4"])
        print("subtitles:", sub_desc)
        log_event(ep, f"burned subtitles: {sub_desc}")

    # 6. chapters
    ch = timing["chapters"]
    warn = []
    if vertical:
        pass  # Shorts have no chapter markers; chapters.txt is still written for the record
    elif len(ch) < 3:
        warn.append("YouTube needs at least 3 chapters for chapter markers")
    for c1, c2 in ([] if vertical else zip(ch, ch[1:])):
        if c2["start"] - c1["start"] < 10:
            warn.append(f"chapter '{c1['title']}' is shorter than 10 s (YouTube minimum)")
    (final / "chapters.txt").write_text("\n".join(f"{fmt_ts(0 if i == 0 else c['start'])} {c['title']}"
                                                  for i, c in enumerate(ch)) + "\n")
    shutil.copy(ep / "02-script.md", final / "script.md")
    for w in warn:
        print("WARN", w)
    log_event(ep, "assembled final deliverables")
    print("done:", *sorted(p.name for p in final.iterdir()))


if __name__ == "__main__":
    main()
