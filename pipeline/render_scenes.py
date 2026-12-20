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
or a percentage of the spoken line ("40%"), or "word:N" (just after the Nth word: the start of
word N+1 - real Whisper time when timing.json has "words" for the line, else spread evenly),
or "word:edge" (the START of the spoken word "edge" in tts_text; "word:no#2" = its 2nd use).
--check also prints WARN lines (not blocking): a pop whose text is said in the line but lands
more than 0.3 s outside that word ("sync": false waives it), and (Shorts) a credit pill that animates.
`until` (same formats) makes an element disappear. `dur` = draw-in time (0.5s).
`out: true` (or out: <seconds>) plays the entrance backwards just before `until`.

Frame format comes from the episode (state.json "format", see common.episode_format):
long_horizontal 1920x1080 (default) or short_vertical 1080x1920 (Shorts + cartoon
elements from pipeline/cartoon.py).

    python3 pipeline/render_scenes.py EP --check     # overlap check + sample frames only
    python3 pipeline/render_scenes.py EP             # render all missing scenes
    python3 pipeline/render_scenes.py EP --only p003 --force
    python3 pipeline/render_scenes.py EP --only p004 --out /tmp/x   # scratch copy (benchmarks, A/B tests)

Each rendered scene prints its speed (render seconds per video second). After the first
scene it prints an ETA for the rest; if the ETA passes ~540 s it says how many video
seconds fit in one 600 s tool call, so the render can be split with --only (or run in the
background through pipeline/heavy.sh with a log).
"""
from __future__ import annotations

import argparse
import itertools
import re
import subprocess
import sys
import time
from pathlib import Path

from PIL import Image

import cartoon
import stickman as sm
from common import REPO, VIDEO, episode_dir, episode_format, load_json, load_script, log_event, save_json
from stickman import CONTINUOUS, Canvas, text_bbox

FPS = VIDEO["fps"]
# Burned subtitles (2 lines, centred) measured on ep02: x 536-1382, y 902-996.
# Keep drawings out of this box (with margin); outside it, drawings may go to y 1040.
SUB_BOX = (420, 880, 1500, 1010)
# Vertical Shorts (1080x1920) safe areas: burned subtitles sit at y ~1400-1560;
# the Shorts UI covers the top strip, the action buttons (right side, lower half)
# and the title/channel overlay at the bottom.
V_SUB_BOX = (60, 1395, 1020, 1565)
V_TOP = 140                         # only the credit pill may sit above this
V_RIGHT_BUTTONS = (940, 960, 1080, 1920)
V_BOTTOM = 1700                     # keep foreground drawings above this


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
        ref = v.split(":", 1)[1].strip()
        if not ref.isdigit():                       # "word:edge" / "word:no#2" -> start of that word
            i = word_index(ref, seg.get("tokens") or [])
            ws = seg.get("words")
            if ws and len(ws) == words + 1:
                return off + ws[i]
            return off + seg["speech"] * i / max(words, 1)
        n = int(ref)
        ws = seg.get("words")
        if ws and len(ws) == words + 1:
            return off + ws[max(0, min(n, words))]
        return off + seg["speech"] * min(n, words) / max(words, 1)
    return off + float(v)


def norm_word(w: str) -> str:
    return re.sub(r"[^a-z0-9']", "", w.lower().replace("\u2019", "'"))


def word_index(ref: str, tokens) -> int:
    """0-based index of the spoken word `ref` ("edge", or "no#2" for the 2nd "no") in the line's tts_text."""
    w, _, k = ref.partition("#")
    hits = [i for i, t in enumerate(tokens) if norm_word(t) == norm_word(w)]
    k = int(k) if k.isdigit() else 1
    if len(hits) < k:
        raise ValueError(f"'word:{ref}': the word {w!r} is not spoken {'' if k == 1 else f'{k} times '}in this line")
    return hits[k - 1]


def element_text(el):
    if el["type"] == "button":
        return el.get("text", cartoon.BUTTON_TEXT.get(el.get("kind", "like"), ""))
    return el.get("text")


def scene_warnings(pid, els, seg, words, fmt="long_horizontal"):
    """Non-blocking warnings (printed as WARN by --check and before a render):
    - Shorts: a credit pill that animates (fade/pop/out) blinks at every cut (ep15 final QA failure);
    - a pop whose text is said in its line but starts > 0.3 s before that word starts or after the
      next word starts (ep15: the EDGE?/CENTER? bubbles came 2 s early). `"sync": false` on an
      element waives it (a label deliberately shown away from its word)."""
    warns = []
    if fmt == "short_vertical":
        for el in els:
            if el["type"] == "credit" and (el.get("anim", "none") != "none" or el.get("out")):
                warns.append(f"{pid}: credit {el.get('text', '')!r} animates (anim {el.get('anim')!r}"
                             f"{', out' if el.get('out') else ''}) - it will blink at the cut; use \"anim\": \"none\"")
    toks = [norm_word(t) for t in seg.get("tokens") or []]
    ws = seg.get("words")
    if not toks or not ws or len(ws) != words + 1:
        if any(str(el.get("at", "")).startswith("word:") for el in els):
            warns.append(f"{pid}: no Whisper word times for this line - word: times are an even-spread estimate")
        return warns
    off = seg["speech_start"] - seg["start"]
    for el in els:
        txt = element_text(el)
        if not txt or el["type"] == "credit" or el.get("sync") is False:
            continue
        phrase = [w for w in (norm_word(x) for x in txt.split()) if w]
        n = len(phrase)
        starts = [i for i in range(len(toks) - n + 1) if n and toks[i:i + n] == phrase]
        if not starts:
            continue                                   # text is not said in this line: no tie to check
        a0 = resolve_time(el.get("at"), seg, words) - off
        best = min(starts, key=lambda i: max(ws[i] - a0, a0 - ws[i + 1], 0))
        w0, w1 = ws[best], ws[best + 1]
        miss = w0 - a0 if a0 < w0 else (a0 - w1 if a0 > w1 else 0.0)
        if miss > 0.3:
            when = "before" if a0 < w0 else "after"
            warns.append(f"{pid}: {el['type']} {txt!r} pops at {a0:.2f}s, {miss:.2f}s {when} the word "
                         f"{' '.join(phrase)!r} ({w0:.2f}-{w1:.2f}s) - use \"at\": \"word:{phrase[0]}\"")
    return warns


def element_bbox(el):
    t = el["type"]
    if t in ("text", "label"):
        return text_bbox(el["text"], el["x"], el["y"], el.get("size", 64 if t == "text" else 44))
    if t == "box":
        return tuple(el["xy"])
    if t == "stickman":
        h = el.get("h", 320)
        return (el["x"] - h * 0.3, el["y"] - h, el["x"] + h * 0.3, el["y"])
    if t == "spark":
        r = el.get("r", 40)
        return (el["x"] - r, el["y"] - r, el["x"] + r, el["y"] + r)
    if t == "circle":
        return (el["x"] - el["r"], el["y"] - el["r"], el["x"] + el["r"], el["y"] + el["r"])
    if t in cartoon.SPECS and t not in cartoon.BACKDROP:
        return cartoon.bbox(el)
    return None


def overlap(a, b, pad=12):
    return not (a[2] + pad <= b[0] or b[2] + pad <= a[0] or a[3] + pad <= b[1] or b[3] + pad <= a[1])


def check_vertical(pid, el, bb):
    name = f"{pid}: {el['type']} {el.get('text', '')!r}"
    box = tuple(round(v) for v in bb)
    if el["type"] == "credit":
        return [f"{name} touches the frame edge {box}"] if bb[0] < 10 or bb[2] > sm.W - 10 or bb[1] < 10 else []
    if bb[0] < 40 or bb[2] > sm.W - 40 or bb[3] > sm.H - 40:
        return [f"{name} touches the frame edge {box}"]
    if bb[1] < V_TOP:
        return [f"{name} is in the top {V_TOP} px (Shorts UI) {box}"]
    if overlap(bb, V_SUB_BOX, pad=0):
        return [f"{name} reaches into the subtitle band y {V_SUB_BOX[1]}-{V_SUB_BOX[3]} {box}"]
    if overlap(bb, V_RIGHT_BUTTONS, pad=0):
        return [f"{name} is under the Shorts buttons (right {sm.W - V_RIGHT_BUTTONS[0]} px of the lower half) {box}"]
    if bb[3] > V_BOTTOM:
        return [f"{name} is below y {V_BOTTOM} (Shorts title overlay) {box}"]
    return []


def check_scene(pid, els, seg, words, fmt="long_horizontal"):
    issues = []
    timed = []
    vertical = fmt == "short_vertical"
    for el in els:
        if el["type"] not in sm.DRAW:
            issues.append(f"{pid}: unknown element type {el['type']!r}")
            continue
        for key in ("path", "photo"):
            if el.get(key) and el["type"] in ("photo", "panel") and not (REPO / el[key]).exists():
                issues.append(f"{pid}: {el['type']} file not found: {el[key]}")
        bb = element_bbox(el)
        if bb is None:
            continue
        a0 = resolve_time(el.get("at"), seg, words)
        a1 = resolve_time(el["until"], seg, words) if "until" in el else seg["duration"]
        timed.append((el, bb, a0, a1))
        if vertical:
            issues += check_vertical(pid, el, bb)
        elif bb[0] < 40 or bb[1] < 40 or bb[2] > sm.W - 40 or bb[3] > sm.H - 40:
            issues.append(f"{pid}: {el['type']} {el.get('text', '')!r} touches the frame edge {tuple(round(v) for v in bb)}")
        elif overlap(bb, SUB_BOX, pad=0):
            issues.append(f"{pid}: {el['type']} {el.get('text', '')!r} reaches into the subtitle area {tuple(round(v) for v in bb)}")
        if a0 >= seg["duration"]:
            issues.append(f"{pid}: {el['type']} {el.get('text', '')!r} appears after the scene ends")
    for (e1, b1, s1, t1), (e2, b2, s2, t2) in itertools.combinations(timed, 2):
        if s1 >= t2 or s2 >= t1:
            continue  # never on screen together
        texty = {"text", "label", "box"} | cartoon.TEXTY
        if (e1["type"] in texty or e2["type"] in texty) and overlap(b1, b2):
            if {e1["type"], e2["type"]} == {"box"} or e1.get("allow_overlap") or e2.get("allow_overlap"):
                continue
            if e1["type"] == "box" and e2["type"] != "box" and inside(b2, b1):
                continue
            if e2["type"] == "box" and e1["type"] != "box" and inside(b1, b2):
                continue
            issues.append(f"{pid}: overlap {e1['type']} {e1.get('text', e1.get('label', ''))!r} x "
                          f"{e2['type']} {e2.get('text', e2.get('label', ''))!r}")
    issues += layer_issues(pid, els, seg, words)
    photos = [e for e in els if e["type"] == "photo" or (e["type"] == "panel" and e.get("photo"))]
    if photos and not any(e["type"] == "credit" for e in els):
        issues.append(f"{pid}: photo used without a credit pill (add a 'credit' element)")
    return issues


# Props that may cover a kid's face. Text-like elements are already covered by the overlap check
# above; backdrops by the draw-order check; a beam is translucent light with a conservative box.
HEAD_SKIP = {"text", "label", "beam"} | cartoon.TEXTY | cartoon.BACKDROP
HEAD_MIN_SHARE = 0.10   # flag when a prop covers >= 10% of the head box (a held hot tub touches ~4%)


def kid_head_box(el):
    """Head + hat of a cartoon kid (see cartoon.draw_kid: head centre y-80u r 16u, hat bobble to y-108.5u)."""
    u = el.get("h", 420) / 100
    return (el["x"] - 18 * u, el["y"] - 108 * u, el["x"] + 18 * u, el["y"] - 64 * u)


def area(b):
    return max(0.0, b[2] - b[0]) * max(0.0, b[3] - b[1])


def keyframes(els, seg, words):
    """Times (from segment start) where the set of visible elements or their state changes."""
    ts = {0.0, max(0.0, seg["duration"] - 0.05)}
    for el in els:
        a0 = resolve_time(el.get("at"), seg, words)
        ts |= {a0 + 0.04, a0 + el.get("dur", 0.5)}   # just after it starts drawing, and fully in
        if "until" in el:
            ts.add(resolve_time(el["until"], seg, words) - 0.01)
    return sorted(t for t in ts if 0 <= t < seg["duration"])


def layer_issues(pid, els, seg, words):
    """Draw-order problems, checked at every keyframe of the scene (not only the end frame) - ep13 lesson:
    - a backdrop (photo / panel / ground / ocean) listed AFTER a foreground element is painted over it
      (ep13: a photo fading in covered the credit pill and headline);
    - a prop listed after a kid covers the kid's head (ep13: hot tub over the kid's head).
    `"allow_overlap": true` on either element waives it."""
    issues, seen = [], set()
    order = {id(e): i for i, e in enumerate(els)}

    def name(e):
        lab = e.get("text") or e.get("kind")
        return f"{e['type']} {lab!r}" if lab else e["type"]

    for t in keyframes(els, seg, words):
        vis = [e for e, p in frame_state(els, t, seg, words)[0] if p > 0]
        for top in vis:
            if top.get("allow_overlap"):
                continue
            if top["type"] == "photo" or (top["type"] in cartoon.BACKDROP and top["type"] in cartoon.SPECS):
                tb = (0, 0, sm.W, sm.H) if top["type"] == "photo" else cartoon.bbox(top)
                for low in vis:
                    if order[id(low)] >= order[id(top)] or low.get("allow_overlap"):
                        continue
                    if low["type"] in cartoon.BACKDROP or low["type"] == "photo":
                        continue   # backdrop over backdrop is normal layering
                    lb = element_bbox(low)
                    if lb and overlap(lb, tb, pad=0) and (k := ("order", id(top), id(low))) not in seen:
                        seen.add(k)
                        issues.append(f"{pid}: {top['type']} is drawn over {name(low)} at {t:.1f}s (it is listed "
                                      f"after it in scenes.json - move the {top['type']} earlier in the list)")
            elif top["type"] not in HEAD_SKIP:
                pb = element_bbox(top)
                if not pb:
                    continue
                for kid in vis:
                    if kid["type"] != "kid" or kid is top or kid.get("allow_overlap") or order[id(kid)] > order[id(top)]:
                        continue
                    hb = kid_head_box(kid)
                    ib = (max(pb[0], hb[0]), max(pb[1], hb[1]), min(pb[2], hb[2]), min(pb[3], hb[3]))
                    if area(ib) >= HEAD_MIN_SHARE * area(hb) and (k := ("head", id(top), id(kid))) not in seen:
                        seen.add(k)
                        issues.append(f"{pid}: {name(top)} covers the kid's head at {t:.1f}s "
                                      f"({area(ib) / area(hb):.0%} of the head box) - move/shrink it, or list it "
                                      f"before the kid")
    return issues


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
        p = min(1.0, (t - a0) / el.get("dur", 0.5))
        if el.get("out") and "until" in el:
            od = el["out"] if isinstance(el["out"], (int, float)) and not isinstance(el["out"], bool) else 0.35
            p = min(p, max(0.0, (resolve_time(el["until"], seg, words) - t) / od))
        if p < 1 or el["type"] in CONTINUOUS or el.get("pose") == "walk" or cartoon.is_live(el):
            anim = True
        state.append((el, p))
    return state, anim


def draw_frame(state, t, ss, seg=None, total=None) -> Image.Image:
    cv = Canvas(ss)
    cv.seg, cv.total = seg, total
    for el, p in state:
        sm.DRAW[el["type"]](cv, el, p, t)
    return cv.finish()


def render_scene(ep, pid, els, seg, words, ss, out, total=None):
    n = max(1, round(seg["duration"] * FPS))
    out.parent.mkdir(parents=True, exist_ok=True)
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                           "-s", f"{sm.W}x{sm.H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
                           "-crf", "18", "-pix_fmt", "yuv420p", "-threads", "4", str(out)], stdin=subprocess.PIPE)
    last_key, last_bytes = None, None
    for f in range(n):
        t = f / FPS
        state, anim = frame_state(els, t, seg, words)
        key = None if anim else tuple(id(e) for e, _ in state)
        if key is not None and key == last_key:
            ff.stdin.write(last_bytes); continue
        b = draw_frame(state, t, ss, seg, total).tobytes()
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
    ap.add_argument("--out", help="render into this directory instead of work/renders/scenes "
                    "(scratch/benchmark; not logged in state.json)")
    a = ap.parse_args()

    ep = episode_dir(a.episode)
    fmt = episode_format(ep)
    sm.set_format(fmt)
    script = load_script(ep)
    timing = load_json(ep / "work" / "timing.json")
    if not timing:
        sys.exit("work/timing.json missing - build it from the FINAL voice first (build_timing.py)")
    scenes = load_json(ep / "scenes.json")
    if not scenes:
        sys.exit("scenes.json missing")
    words = {p["id"]: len(p["tts_text"].split()) for p in script["paragraphs"]}

    tts = {p["id"]: p["tts_text"].split() for p in script["paragraphs"]}
    issues, warns, broken = [], [], set()
    for seg in timing["segments"]:
        if seg["id"] not in scenes:
            issues.append(f"{seg['id']}: no scene in scenes.json")
            continue
        seg["tokens"] = tts[seg["id"]]
        els = scenes[seg["id"]]["elements"]
        bad = []
        for el in els:
            for k in ("at", "until"):
                try:
                    resolve_time(el.get(k), seg, words[seg["id"]])
                except ValueError as e:
                    bad.append(f"{seg['id']}: {el['type']} {el.get('text', '')!r} {k}: {e}")
        if bad:
            issues += bad
            broken.add(seg["id"])
            continue
        issues += check_scene(seg["id"], els, seg, words[seg["id"]], fmt)
        warns += scene_warnings(seg["id"], els, seg, words[seg["id"]], fmt)
    for w in warns:
        print("WARN", w)

    if a.check:
        frames = ep / "work" / "frames"
        frames.mkdir(parents=True, exist_ok=True)
        thumbs = []
        tw, th, cols = (480, 270, 4) if fmt != "short_vertical" else (270, 480, 6)
        for seg in timing["segments"]:
            if seg["id"] not in scenes or seg["id"] in broken or (a.only and seg["id"] not in a.only):
                continue
            els = scenes[seg["id"]]["elements"]
            t = seg["duration"] - 0.05
            st, _ = frame_state(els, t, seg, words[seg["id"]])
            im = draw_frame(st, t, 1, seg, timing["total"])
            im.save(frames / f"{seg['id']}-end.png")
            thumbs.append(im.resize((tw, th)))
        if thumbs:
            cols = min(cols, len(thumbs)) if fmt == "short_vertical" else cols
            rows = (len(thumbs) + cols - 1) // cols
            for page in range(0, rows, 6):
                sheet = Image.new("RGB", (cols * tw, min(6, rows - page) * th), "white")
                for i, tb in enumerate(thumbs[page * cols:(page + 6) * cols]):
                    sheet.paste(tb, ((i % cols) * tw, (i // cols) * th))
                sheet.save(frames / f"contact-sheet-{page // 6 + 1}.png")
        save_json(ep / "work" / "frames" / "layout-issues.json", issues)
        save_json(ep / "work" / "frames" / "layout-warnings.json", warns)
        for i in issues:
            print("ISSUE", i)
        print(f"{len(issues)} layout issues, {len(warns)} warnings; sample frames in {frames}")
        sys.exit(1 if issues else 0)

    if issues:
        for i in issues:
            print("ISSUE", i)
        sys.exit("fix layout issues first (run with --check)")

    out_dir = Path(a.out) if a.out else ep / "work" / "renders" / "scenes"
    todo = [seg for seg in timing["segments"] if not (a.only and seg["id"] not in a.only)
            and (a.force or not (out_dir / f"{seg['id']}.mp4").exists())]
    left = sum(seg["duration"] for seg in todo)
    done, spent, video = 0, 0.0, 0.0
    for seg in todo:
        pid = seg["id"]
        t0 = time.monotonic()
        render_scene(ep, pid, scenes[pid]["elements"], seg, words[pid], a.ss, out_dir / f"{pid}.mp4", timing["total"])
        dt = time.monotonic() - t0
        done, spent, video, left = done + 1, spent + dt, video + seg["duration"], left - seg["duration"]
        print(f"rendered {pid} ({seg['duration']:.1f}s video in {dt:.0f}s, {dt / seg['duration']:.1f} s/s)", flush=True)
        if done == 1 and left > 0:
            rate = spent / video
            eta = left * rate
            print(f"ETA: {eta:.0f}s for the remaining {left:.1f}s of video at {rate:.1f} s/s", flush=True)
            if spent + eta > 540:
                print(f"WARN: this run will take about {spent + eta:.0f}s, more than a 600 s tool call allows. "
                      f"Render about {540 / rate:.0f}s of video per call (--only ...), or run it in the "
                      f"background through pipeline/heavy.sh with a log.", flush=True)
    if done:
        print(f"total: {done} scenes, {video:.1f}s video in {spent:.0f}s ({spent / video:.1f} s/s)", flush=True)
    if not a.out:
        log_event(ep, f"render_scenes: {done} scenes rendered")


if __name__ == "__main__":
    main()
