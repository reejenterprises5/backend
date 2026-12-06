#!/usr/bin/env python3
"""Step 7: automated final check. Writes final/qa-report.json.

Checks: video/audio lengths match, length matches the timing plan, captions
end inside the video, chapters valid, loudness near -14 LUFS, and extracts
sample frames (with the words that should be spoken there) for a visual check.
Claude cannot hear audio: the owner's single watch-through is the final check.
"""
import argparse
import random
import re
import subprocess
import sys

from PIL import Image, ImageDraw

from common import CHANNEL, episode_dir, load_json, load_script, now, run, save_json, stream_duration, true_peak_db
from stickman import font


def loudness(path):
    err = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af", "ebur128", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    m = re.findall(r"I:\s+(-?[\d.]+) LUFS", err)
    return float(m[-1]) if m else None


def silences(path, min_len=3.0, noise="-60dB"):
    """[(start, end)] of digital silence longer than min_len seconds in the audio track."""
    err = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-vn", "-af",
                          f"silencedetect=noise={noise}:d={min_len}", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    starts = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", err)]
    ends = [float(x) for x in re.findall(r"silence_end: (-?[\d.]+)", err)]
    total = stream_duration(path, "a") or 0.0
    return [(max(s, 0.0), ends[i] if i < len(ends) else total) for i, s in enumerate(starts)]


def end_screen_windows(timing, scenes, intro, outro):
    """Time ranges (s) where long silence is intended: the intro/outro clips and scenes marked "end_screen": true."""
    win = []
    if intro:   # intro clip + the lead-in before the first line
        win.append((0.0, intro + timing.get("lead_in", 0.5)))
    if outro:
        win.append((intro + timing["total"], intro + timing["total"] + outro))
    for seg in timing["segments"]:
        if (scenes.get(seg["id"]) or {}).get("end_screen"):
            win.append((intro + seg["start"], intro + seg["end"]))
    return win


def parse_chapters(lines):
    """[(seconds, title)] from chapters.txt lines ("m:ss Title" or "h:mm:ss Title"); unparsable lines give None."""
    out = []
    for ln in lines:
        m = re.match(r"^(?:(\d+):)?(\d+):(\d{2})\s+(.+)$", ln.strip())
        out.append(None if not m else (int(m.group(1) or 0) * 3600 + int(m.group(2)) * 60 + int(m.group(3)), m.group(4)))
    return out


def chapter_problems(chapters, outro_start, tol=1.0):
    """Reasons chapters.txt cannot ship. With an outro clip, the last chapter must start where the clip starts
    (Ep7: 9:00 listed, the real outro began at 9:16; a hand check caught it)."""
    if not chapters or any(c is None for c in chapters):
        return ["a chapter line is not 'm:ss Title'"]
    bad = []
    times = [c[0] for c in chapters]
    if times != sorted(times) or len(set(times)) != len(times):
        bad.append("chapter times are not strictly increasing")
    if outro_start is not None and abs(times[-1] - outro_start) > tol:
        bad.append(f"last chapter '{chapters[-1][1]}' starts at {times[-1]}s but the outro starts at {outro_start:.1f}s "
                   f"(difference over {tol:g} s)")
    return bad


def brand_problems(brand, final_approved):
    """(failures, warnings) for decisions that must not ship empty: brand.json required_before_final.
    Before the owner approves the final they are warnings (the owner is asked at the gate); after, failures."""
    msgs = []
    for key in brand.get("required_before_final", []):
        val = str(brand.get(key, "") or "").strip()
        if not val or "placeholder" in val.lower() or re.search(r"\btodo\b", val, re.I):
            msgs.append(f"brand.{key} is {'empty' if not val else 'a placeholder'}: ask the owner before posting")
    return (msgs, []) if final_approved else ([], msgs)


_TEXT_KEYS = ("text", "caption", "title", "label", "words", "tag")


def onscreen_texts(scenes):
    """All text strings drawn on screen by scenes.json elements (text/caption/title/label...), whitespace-joined."""
    out = []
    for sc in (scenes or {}).values():
        for el in (sc or {}).get("elements", []) if isinstance(sc, dict) else []:
            for k in _TEXT_KEYS:
                v = el.get(k)
                if isinstance(v, str) and v.strip():
                    out.append(" ".join(v.split()))
    return out


def _core_words(text):
    t = re.sub(r"^\W*next\s+time\W*", "", text.strip(), flags=re.I)
    return {w for w in re.findall(r"[a-z']+", t.lower()) if len(w) > 3}


def _covers(text, core):
    return bool(core) and len(core & set(re.findall(r"[a-z']+", text.lower()))) >= max(2, int(len(core) * 0.7 + 0.5))


def teaser_problem(brand_teaser, scenes, srt_text):
    """Warning when the next-episode teaser is both drawn on screen AND in the captions (Ep8: shown twice). The teaser
    is brand.json `teaser` plus any on-screen text that starts with 'Next time'."""
    onscreen = onscreen_texts(scenes)
    cands = [t for t in [brand_teaser or ""] + [t for t in onscreen if re.match(r"\W*next\s+time", t, re.I)] if t.strip()]
    caps = " ".join(l for l in srt_text.splitlines() if l.strip() and not l.strip().isdigit() and "-->" not in l)
    for t in cands:
        core = _core_words(t)
        if any(_covers(o, core) for o in onscreen) and _covers(caps, core):
            return (f"the teaser ({t[:60]!r}) appears both on screen and in the captions/narration: show it once "
                    f"(on-screen only, or spoken only) unless the owner wants both")
    return None


def thumbnail_problem(final_dir, state):
    """Warning text when several thumbnails exist and no choice is recorded (state.py EP choose thumbnail thumbnail-a.png)."""
    thumbs = sorted(p.name for p in final_dir.glob("thumbnail*.png")) if final_dir.is_dir() else []
    if len(thumbs) < 2:
        return None
    note = str(((state.get("approvals") or {}).get("final_watch") or {}).get("note", ""))
    if (state.get("choices") or {}).get("thumbnail") or re.search(r"thumbnail", note, re.I):
        return None
    return (f"{len(thumbs)} thumbnails ({', '.join(thumbs)}) and no choice recorded: ask the owner at the final-watch gate, "
            f"then `python3 pipeline/state.py EP choose thumbnail <file>`")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("episode")
    ap.add_argument("--samples", type=int, default=8)
    a = ap.parse_args()
    ep = episode_dir(a.episode)
    final = ep / "final"
    timing = load_json(ep / "work" / "timing.json")
    script = load_script(ep)
    asm = load_json(ep / "work" / "assembly.json", {})  # intro/outro lengths written by assemble.py
    intro, outro = asm.get("intro", 0.0), asm.get("outro", 0.0)
    expect = timing["total"] + intro + outro
    checks, ok, warnings = [], True, []

    def check(name, passed, detail=""):
        nonlocal ok
        ok &= bool(passed)
        checks.append({"check": name, "pass": bool(passed), "detail": detail})
        print(("PASS " if passed else "FAIL ") + name, detail)

    for f in ("episode.mp4", "episode-no-subs.mp4", "captions.srt", "chapters.txt", "script.md"):
        check(f"exists: {f}", (final / f).exists())
    for f in ("episode.mp4", "episode-no-subs.mp4"):
        p = final / f
        if not p.exists():
            continue
        v, au = stream_duration(p, "v"), stream_duration(p, "a")
        check(f"{f}: video/audio length match", v and au and abs(v - au) < 0.15, f"video {v:.2f}s audio {au:.2f}s")
        check(f"{f}: length matches plan", v and abs(v - expect) < 0.5,
              f"{v:.2f}s vs plan {expect:.2f}s" + (f" (incl. intro {intro:.1f}s, outro {outro:.1f}s)" if intro or outro else ""))
    srt = (final / "captions.srt").read_text() if (final / "captions.srt").exists() else ""
    ends = re.findall(r"--> (\d+):(\d+):(\d+),(\d+)", srt)
    if ends:
        h, m, s, ms = map(int, ends[-1])
        last = h * 3600 + m * 60 + s + ms / 1000
        check("captions end inside video", last <= timing["total"] + intro + 0.1, f"last cue {last:.1f}s")
    chap = (final / "chapters.txt").read_text().splitlines() if (final / "chapters.txt").exists() else []
    check("chapters start at 0:00", bool(chap) and chap[0].startswith("0:00"))
    check("at least 3 chapters", len(chap) >= 3, f"{len(chap)} chapters")
    outro_start = asm.get("outro_start") if outro else None
    if outro and outro_start is None:
        outro_start = intro + timing["total"]
    bad_ch = chapter_problems(parse_chapters(chap), outro_start)
    check("chapters match the video (last chapter = outro start)", not bad_ch, "; ".join(bad_ch))
    if (final / "episode.mp4").exists():
        lufs = loudness(final / "episode.mp4")
        check("loudness about -14 LUFS", lufs is not None and -16.5 <= lufs <= -12.5, f"{lufs} LUFS")
        tp = true_peak_db(final / "episode.mp4")
        check("true peak at or below -1.0 dBTP", tp is not None and tp <= -1.0, f"{tp} dBTP")

    # silence: more than 3 s of digital silence is a bug (dropped audio) unless it is the marked end screen
    if (final / "episode.mp4").exists():
        wins = end_screen_windows(timing, load_json(ep / "scenes.json", {}) or {}, intro, outro)
        bad = [(s0, s1) for s0, s1 in silences(final / "episode.mp4")
               if not any(s0 >= w0 - 0.3 and s1 <= w1 + 0.3 for w0, w1 in wins)]
        check("no unplanned silence over 3 s", not bad,
              ", ".join(f"{s0:.1f}-{s1:.1f}s" for s0, s1 in bad) + (" (mark end-screen scenes with end_screen: true)" if bad else
                                                                    f"(allowed end-screen windows: {len(wins)})"))

    # intro/outro: what was assembled vs what the plan says (state.json "plan" or channel/brand.json use_intro/use_outro)
    brand = load_json(CHANNEL / "brand.json", {}) or {}
    plan = (load_json(ep / "state.json", {}) or {}).get("plan", {})
    for name, got in (("intro", intro), ("outro", outro)):
        want = plan.get(name, brand.get(f"use_{name}"))
        if want is None:
            warnings.append(f"{name}: no plan recorded (set use_{name} in channel/brand.json or plan.{name} in state.json); "
                            f"assembled: {'yes, %.1fs' % got if got else 'no'}")
        else:
            check(f"{name} present as planned", bool(want) == bool(got), f"plan {'yes' if want else 'no'}, assembled {got:.1f}s")

    # decisions that must not ship as placeholders (channel/brand.json "required_before_final"); warn only
    texts = " ".join([(final / "script.md").read_text() if (final / "script.md").exists() else ""])
    state = load_json(ep / "state.json", {}) or {}
    fails, warns = brand_problems(brand, bool((state.get("approvals") or {}).get("final_watch")))
    for f in fails:
        check("decision made: " + f.split(" is ")[0], False, f + " (the owner already approved the final)")
    warnings += warns
    if re.search(r"placeholder|\bTODO\b|\bTBD\b", texts, re.I):
        warnings.append("script.md contains 'placeholder'/'TODO'/'TBD' text (e.g. a next-episode teaser): confirm with the owner")
    tp_ = teaser_problem(brand.get("teaser", ""), load_json(ep / "scenes.json", {}) or {}, srt)
    if tp_:
        warnings.append(tp_)
    tw = thumbnail_problem(final, state)
    if tw:
        warnings.append(tw)
    for w in warnings:
        print("WARN", w)

    # sample frames for Claude to look at: does the picture match the words?
    by_id = {p["id"]: p for p in script["paragraphs"]}
    segs = timing["segments"]
    random.seed(0)
    picks = sorted(random.sample(range(len(segs)), min(a.samples, len(segs))))
    out = ep / "work" / "frames" / "final-check"
    out.mkdir(parents=True, exist_ok=True)
    tiles = []
    for i in picks:
        seg = segs[i]
        t = intro + seg["speech_start"] + seg["speech"] * 0.6
        png = out / f"{seg['id']}.png"
        run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t:.2f}", "-i", final / "episode.mp4", "-frames:v", "1", png])
        im = Image.open(png).resize((960, 540))
        tile = Image.new("RGB", (960, 640), "white")
        tile.paste(im, (0, 0))
        d = ImageDraw.Draw(tile)
        txt = f"{seg['id']} @ {t:.1f}s  VISUAL: {by_id[seg['id']]['visual'][:90]}"
        d.text((10, 552), txt, fill="black", font=font(18))
        d.text((10, 582), "SAYS: " + by_id[seg["id"]]["text"][:110], fill="#444", font=font(18))
        tiles.append(tile)
    sheet = Image.new("RGB", (1920, 640 * ((len(tiles) + 1) // 2)), "white")
    for i, tl in enumerate(tiles):
        sheet.paste(tl, ((i % 2) * 960, (i // 2) * 640))
    sheet.save(out / "final-contact-sheet.png")
    print("sample frames:", out / "final-contact-sheet.png")

    save_json(final / "qa-report.json", {"checked": now(), "pass": ok, "checks": checks, "warnings": warnings,
                                         "frames_reviewed_by_claude": False, "owner_watched": False})
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
