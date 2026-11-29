#!/usr/bin/env python3
"""Step 5: render every paragraph's scene from scenes.json, timed to the voice.

scenes.json (written by the visual-artist agent):

    {
      "p001": {"elements": [
          {"type": "stickman", "x": 700, "y": 900, "h": 360, "pose": "wave", "at": 0.2},
          {"type": "spark", "x": 1150, "y": 450, "r": 60, "at": "40%"},
          {"type": "label", "text": "battery", "x": 1150, "y": 300, "to": [1150, 400], "at": 1.5}
      ]},
      ...
    }

`at` = when the element appears: seconds after the paragraph's speech starts,
or a percentage of the spoken line ("40%"), or "word:N" (approx time of word N).
`until` (same formats) makes an element disappear. `dur` = draw-in time (0.5s).
`enter: "slide-left|slide-right|slide-up|slide-down"` (or "from-left|from-right|
from-top|from-bottom") slides the finished element into frame (eased, `enter_dur`
0.4 s) instead of drawing it in. `sfx: "<sound>"|"none"` overrides the automatic
sound effect for this element (pipeline/sfx.py, mixed by assemble.py).

    python3 pipeline/render_scenes.py EP --check     # overlap check + sample frames only
    python3 pipeline/render_scenes.py EP             # render all missing scenes
    python3 pipeline/render_scenes.py EP --only p003 --force
"""
from __future__ import annotations

import argparse
import itertools
import subprocess
import sys

from PIL import Image

from common import CHANNEL, VIDEO, episode_dir, load_json, load_script, load_state, log_event, save_json, subtitle_box
from stickman import CONTINUOUS, DRAW, ENTRANCES, H, SLIDE_DUR, W, Canvas, shifted, slide_offset, text_bbox

FPS = VIDEO["fps"]
# Area covered by burned subtitles, derived from the subtitle style in common.py
# (ep02 measured 2 lines at x 536-1382, y 902-996). Keep drawings out of it;
# outside it, drawings may go to y 1040.
SUB_BOX = subtitle_box()


def issues_summary(issues: list[str], limit: int = 30) -> str:
    """State-log line: issue count + scene ids, so it survives loss of work/frames/."""
    ids = sorted({i.split(":", 1)[0] for i in issues})
    shown = " ".join(ids[:limit]) + (f" +{len(ids) - limit} more" if len(ids) > limit else "")
    return f"render_scenes --check: {len(issues)} layout issues" + (f" in {shown}" if ids else "")


def resolve_time(v, seg, words: int) -> float:
    """Return seconds from segment start."""
    off = seg["speech_start"] - seg["start"]
    if v is None:
        return 0.0
    if isinstance(v, (int, float)):
        return off + float(v)
    v = str(v).strip()
    if v.endswith("%"):
        return off + seg["speech"] * float(v[:-1]) / 100
    if v.startswith("word:"):
        n = int(v.split(":")[1])
        return off + seg["speech"] * min(n, words) / max(words, 1)
    return off + float(v)


def element_bbox(el):
    t = el["type"]
    if t in ("text", "label"):
        return text_bbox(el["text"], el["x"], el["y"], el.get("size", 64 if t == "text" else 44))
    if t == "box":
        return tuple(el["xy"])
    if t == "stickman":
        h = el.get("h", 320)
        return (el["x"] - h * 0.3, el["y"] - h, el["x"] + h * 0.3, el["y"])
    if t == "host":  # bun + pencil reach above the head
        h = el.get("h", 360)
        return (el["x"] - h * 0.3, el["y"] - h * 1.13, el["x"] + h * 0.3, el["y"])
    if t == "spark":
        r = el.get("r", 40)
        return (el["x"] - r, el["y"] - r, el["x"] + r, el["y"] + r)
    if t == "circle":
        return (el["x"] - el["r"], el["y"] - el["r"], el["x"] + el["r"], el["y"] + el["r"])
    return None


def overlap(a, b, pad=12):
    return not (a[2] + pad <= b[0] or b[2] + pad <= a[0] or a[3] + pad <= b[1] or b[3] + pad <= a[1])


def check_scene(pid, els, seg, words):
    issues = []
    timed = []
    for el in els:
        bb = element_bbox(el)
        if bb is None:
            continue
        a0 = resolve_time(el.get("at"), seg, words)
        a1 = resolve_time(el["until"], seg, words) if "until" in el else seg["duration"]
        timed.append((el, bb, a0, a1))
        if bb[0] < 40 or bb[1] < 40 or bb[2] > W - 40 or bb[3] > H - 40:
            issues.append(f"{pid}: {el['type']} {el.get('text', '')!r} touches the frame edge {tuple(round(v) for v in bb)}")
        elif overlap(bb, SUB_BOX, pad=0):
            issues.append(f"{pid}: {el['type']} {el.get('text', '')!r} reaches into the subtitle area {tuple(round(v) for v in bb)}")
        if a0 >= seg["duration"]:
            issues.append(f"{pid}: {el['type']} {el.get('text', '')!r} appears after the scene ends")
    for el in els:
        if el.get("enter") is not None and el["enter"] not in ENTRANCES:
            issues.append(f"{pid}: {el['type']} {el.get('text', '')!r} unknown enter {el['enter']!r} "
                          f"(use {', '.join(ENTRANCES)})")
        if el.get("sfx") not in (None, "none"):
            from sfx import SOUNDS
            if el["sfx"] not in SOUNDS:
                issues.append(f"{pid}: {el['type']} {el.get('text', '')!r} unknown sfx {el['sfx']!r} "
                              f"(use {', '.join(SOUNDS)} or none)")
    for (e1, b1, s1, t1), (e2, b2, s2, t2) in itertools.combinations(timed, 2):
        if s1 >= t2 or s2 >= t1:
            continue  # never on screen together
        texty = {"text", "label", "box"}
        if (e1["type"] in texty or e2["type"] in texty) and overlap(b1, b2):
            if {e1["type"], e2["type"]} == {"box"} or e1.get("allow_overlap") or e2.get("allow_overlap"):
                continue
            if e1["type"] == "box" and e2["type"] != "box" and inside(b2, b1):
                continue
            if e2["type"] == "box" and e1["type"] != "box" and inside(b1, b2):
                continue
            issues.append(f"{pid}: overlap {e1['type']} {e1.get('text', e1.get('label', ''))!r} x "
                          f"{e2['type']} {e2.get('text', e2.get('label', ''))!r}")
    return issues


def host_issues(ep, timing, scenes):
    """From character.json's from_episode on, the host must be in the first and last scene."""
    char = load_json(CHANNEL / "character.json", {})
    if not char or load_state(ep).get("episode", 0) < char.get("from_episode", 10**9):
        return []
    out = []
    segs = timing["segments"]
    for seg in {segs[0]["id"]: 1, segs[-1]["id"]: 1}:
        els = scenes.get(seg, {}).get("elements", [])
        if not any(e["type"] == char.get("element", "host") for e in els):
            out.append(f"{seg}: intro/outro scene without the host ({char['name']}) - add a 'host' element")
    return out


def inside(a, b):
    return a[0] >= b[0] and a[1] >= b[1] and a[2] <= b[2] and a[3] <= b[3]


def frame_state(els, t, seg, words):
    state = []
    anim = False
    for el in els:
        a0 = resolve_time(el.get("at"), seg, words)
        if t < a0:
            continue
        if "until" in el and t >= resolve_time(el["until"], seg, words):
            continue
        if el.get("enter") in ENTRANCES:  # slides in already drawn
            q = (t - a0) / el.get("enter_dur", SLIDE_DUR)
            if q < 1:
                anim = True
                state.append((shifted(el, *slide_offset(el, q)), 1.0))
                continue
            state.append((el, 1.0))
            if el["type"] in CONTINUOUS or el.get("pose") == "walk":
                anim = True
            continue
        p = min(1.0, (t - a0) / el.get("dur", 0.5))
        if p < 1 or el["type"] in CONTINUOUS or el.get("pose") == "walk":
            anim = True
        state.append((el, p))
    return state, anim


def draw_frame(state, t, ss) -> Image.Image:
    cv = Canvas(ss)
    for el, p in state:
        DRAW[el["type"]](cv, el, p, t)
    return cv.finish()


def render_scene(ep, pid, els, seg, words, ss, out):
    n = max(1, round(seg["duration"] * FPS))
    out.parent.mkdir(parents=True, exist_ok=True)
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
                           "-crf", "18", "-pix_fmt", "yuv420p", "-threads", "4", str(out)], stdin=subprocess.PIPE)
    last_key, last_bytes = None, None
    for f in range(n):
        t = f / FPS
        state, anim = frame_state(els, t, seg, words)
        key = None if anim else tuple(id(e) for e, _ in state)
        if key is not None and key == last_key:
            ff.stdin.write(last_bytes); continue
        b = draw_frame(state, t, ss).tobytes()
        ff.stdin.write(b)
        last_key, last_bytes = key, b
    ff.stdin.close()
    if ff.wait() != 0:
        sys.exit(f"ffmpeg failed on {pid}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("episode")
    ap.add_argument("--check", action="store_true", help="only check layout and write sample frames")
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--ss", type=int, default=2, help="supersampling (1 = fast draft)")
    a = ap.parse_args()

    ep = episode_dir(a.episode)
    script = load_script(ep)
    timing = load_json(ep / "work" / "timing.json")
    if not timing:
        sys.exit("work/timing.json missing - build it from the FINAL voice first (build_timing.py)")
    scenes = load_json(ep / "scenes.json")
    if not scenes:
        sys.exit("scenes.json missing")
    words = {p["id"]: len(p["tts_text"].split()) for p in script["paragraphs"]}

    issues = []
    for seg in timing["segments"]:
        if seg["id"] not in scenes:
            issues.append(f"{seg['id']}: no scene in scenes.json")
            continue
        issues += check_scene(seg["id"], scenes[seg["id"]]["elements"], seg, words[seg["id"]])

    issues += host_issues(ep, timing, scenes)

    if a.check:
        frames = ep / "work" / "frames"
        frames.mkdir(parents=True, exist_ok=True)
        thumbs = []
        for seg in timing["segments"]:
            if seg["id"] not in scenes or (a.only and seg["id"] not in a.only):
                continue
            els = scenes[seg["id"]]["elements"]
            t = seg["duration"] - 0.05
            st, _ = frame_state(els, t, seg, words[seg["id"]])
            im = draw_frame(st, t, 1)
            im.save(frames / f"{seg['id']}-end.png")
            thumbs.append(im.resize((480, 270)))
        if thumbs:
            cols = 4
            rows = (len(thumbs) + cols - 1) // cols
            for page in range(0, rows, 6):
                sheet = Image.new("RGB", (cols * 480, min(6, rows - page) * 270), "white")
                for i, th in enumerate(thumbs[page * cols:(page + 6) * cols]):
                    sheet.paste(th, ((i % cols) * 480, (i // cols) * 270))
                sheet.save(frames / f"contact-sheet-{page // 6 + 1}.png")
        save_json(ep / "work" / "frames" / "layout-issues.json", issues)
        for i in issues:
            print("ISSUE", i)
        print(f"{len(issues)} layout issues; sample frames in {frames}")
        log_event(ep, issues_summary(issues))
        sys.exit(1 if issues else 0)

    if issues:
        for i in issues:
            print("ISSUE", i)
        sys.exit("fix layout issues first (run with --check)")

    out_dir = ep / "work" / "renders" / "scenes"
    done = 0
    for seg in timing["segments"]:
        pid = seg["id"]
        if a.only and pid not in a.only:
            continue
        out = out_dir / f"{pid}.mp4"
        if out.exists() and not a.force:
            continue
        render_scene(ep, pid, scenes[pid]["elements"], seg, words[pid], a.ss, out)
        done += 1
        print(f"rendered {pid} ({seg['duration']:.1f}s)", flush=True)
    log_event(ep, f"render_scenes: {done} scenes rendered")


if __name__ == "__main__":
    main()
