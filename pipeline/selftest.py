#!/usr/bin/env python3
"""Quick regression tests for pipeline checks (light: no renders, no voice).

    python3 pipeline/selftest.py              # pure-python checks, < 1 s
    pipeline/heavy.sh python3 pipeline/selftest.py --measure
        # also burns one worst-case subtitle onto a single 1920x1080 frame with
        # ffmpeg and checks the drawn pixels stay inside render_scenes.SUB_BOX

Exit 1 on any failure.
"""
import argparse
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

import common
import sfx
from check_voice import bad_summary
from prep_script import hook_missing
from render_scenes import SUB_BOX, check_scene, frame_state, issues_summary
from stickman import bounds

FAILS = []


def expect(cond, what):
    print(("ok   " if cond else "FAIL ") + what)
    if not cond:
        FAILS.append(what)


def contains(outer, inner):
    return outer[0] <= inner[0] and outer[1] <= inner[1] and outer[2] >= inner[2] and outer[3] >= inner[3]


def test_sub_box():
    seg = {"start": 0, "speech_start": 0, "speech": 3, "duration": 3}
    expect(SUB_BOX == common.subtitle_box(), "SUB_BOX is derived from the subtitle style")
    expect(contains(SUB_BOX, (536, 902, 1382, 996)), f"SUB_BOX {SUB_BOX} covers ep02 measured subtitles 536,902-1382,996")
    # ep02 regression: drawings at y 900 in the middle of the frame hid under subtitles
    for el in ({"type": "label", "text": "tag", "x": 960, "y": 900},
               {"type": "stickman", "x": 760, "y": 900, "h": 300},
               {"type": "box", "xy": [600, 820, 900, 905]}):
        iss = check_scene("p900", [el], seg, 5)
        expect(any("subtitle area" in i for i in iss), f"{el['type']} reaching y 900 is flagged")
    iss = check_scene("p901", [{"type": "stickman", "x": 960, "y": 860, "h": 300}], seg, 5)
    expect(not any("subtitle area" in i for i in iss), "stickman with feet at y 860 is not flagged")
    iss = check_scene("p902", [{"type": "stickman", "x": 200, "y": 1000, "h": 300}], seg, 5)
    expect(not any("subtitle area" in i for i in iss), "drawing beside the subtitles (x 200, y 1000) is not flagged")
    # the box must follow a style change
    old = dict(common.SUBTITLE_STYLE)
    try:
        common.SUBTITLE_STYLE["FontSize"] = 16
        bigger = common.subtitle_box()
        common.SUBTITLE_STYLE.update(old, MarginV=40)
        higher = common.subtitle_box()
    finally:
        common.SUBTITLE_STYLE.clear(); common.SUBTITLE_STYLE.update(old)
    expect(bigger[1] < SUB_BOX[1] and bigger[0] < SUB_BOX[0], f"bigger font -> bigger box {bigger}")
    expect(higher[1] < SUB_BOX[1] and higher[3] < SUB_BOX[3], f"bigger MarginV -> box moves up {higher}")


def test_hook():
    owner = ("You've used electricity your whole life, but have you ever wondered where it comes from? Most people "
             "think it's electrons flowing from the power plant, but the reality is completely different.")
    expect(hook_missing(owner) == [], "owner's example hook passes")
    loose = ("You charge a battery every day, but have you ever wondered what's inside? Most of us picture a tiny "
             "tank of electricity. The truth is far stranger.")
    expect(hook_missing(loose) == [], "loose wording of the 3 beats passes")
    expect(len(hook_missing("Nothing inside a battery spins. Nothing burns.")) == 4, "ep02's old opening warns on all beats")
    expect(len(hook_missing("You use it every day. Have you ever wondered how?")) == 2, "missing myth/reality warns")


def test_logs():
    res = {"p017": {"ok": False, "reasons": ["word error 12%"]}, "p030": {"ok": False, "reason": "missing"}}
    msg = bad_summary(res, ["p017", "p030"])
    expect(msg == "check_voice: 2 lines need regenerating: p017 (word error 12%), p030 (missing)", f"voice log: {msg}")
    expect(bad_summary({}, []) == "check_voice: 0 lines need regenerating", "voice log with no failures")
    msg = issues_summary(["p020: label 'x' reaches into the subtitle area (1,2,3,4)", "p027: overlap a x b",
                          "p020: overlap c x d"])
    expect(msg == "render_scenes --check: 3 layout issues in p020 p027", f"layout log: {msg}")


def test_sfx():
    # two scenes with a 1.4 s chapter pause after the first: p002 starts at 0.5 + 4 + 1.4 = 5.9 s
    timing = {"total": 12.4, "segments": [
        {"id": "p001", "start": 0.0, "speech_start": 0.5, "speech": 4.0, "end": 5.9, "duration": 5.9},
        {"id": "p002", "start": 5.9, "speech_start": 5.9, "speech": 6.0, "end": 12.4, "duration": 6.5}]}
    words = {"p001": 10, "p002": 12}
    # entrance rules only here (cut/chapter whooshes are tested separately below)
    cfg = dict(sfx.DEFAULTS, min_gap_s=1.5, max_per_scene=2, enabled=True,
               auto=dict(sfx.DEFAULTS["auto"], cut=None, chapter=None))
    scenes = {
        "p001": {"elements": [
            {"type": "stickman", "x": 500, "y": 800, "at": 1.0},                  # no auto cue
            {"type": "box", "xy": [900, 200, 1400, 600], "enter": "slide-left", "at": 1.0},   # whoosh @ 1.5
            {"type": "label", "text": "too close", "x": 1000, "y": 700, "at": 1.5},           # pop @ 2.0: dropped
            {"type": "spark", "x": 1200, "y": 400, "at": "90%"},                              # ding @ 4.1
            {"type": "label", "text": "silenced", "x": 300, "y": 300, "at": 3.0, "sfx": "none"}]},
        "p002": {"elements": [
            {"type": "label", "text": "on the cut", "x": 900, "y": 300, "at": 0},  # arrives with the cut: no cue
            {"type": "text", "text": "plain", "x": 900, "y": 300, "at": 1.0},                 # pop @ 6.9 loses
            {"type": "text", "text": "KEY", "x": 900, "y": 500, "at": 1.2, "color": "accent"},  # ding @ 7.1
            {"type": "label", "text": "late a", "x": 300, "y": 300, "at": 3.0},              # pop @ 8.9
            {"type": "label", "text": "under", "x": 300, "y": 700, "at": 4.0},               # 9.9: near thud
            {"type": "path", "points": [[100, 900], [1800, 900]], "at": 4.5, "sfx": "thud"},  # explicit @ 10.4
            {"type": "label", "text": "late b", "x": 300, "y": 500, "at": 6.2}]}}            # 12.1: 3rd auto
    res = sfx.derive_cues(timing, scenes, words, cfg)
    got = [(c["t"], c["sound"], c["scene"], c["element"]) for c in res["cues"]]
    expect(got == [(1.5, "whoosh", "p001", 1), (4.1, "ding", "p001", 3), (7.1, "ding", "p002", 2),
                   (8.9, "pop", "p002", 3), (10.4, "thud", "p002", 5)], f"cues derived + rate-limited: {got}")
    dropped = {(c["scene"], c["element"]): c["dropped"] for c in res["dropped"]}
    expect(("p001", 2) in dropped and "within 1.5 s" in dropped[("p001", 2)], "label 0.5 s after a whoosh is dropped")
    expect(("p002", 1) in dropped, "plain text loses to the accent text 0.2 s later (priority)")
    expect(("p002", 4) in dropped and "thud" in dropped[("p002", 4)], "explicit sfx wins over a nearby auto cue")
    expect(("p002", 6) in dropped and "already has 2" in dropped[("p002", 6)], "max 2 auto cues per scene")
    made = {(c["scene"], c["element"]) for c in res["cues"] + res["dropped"]}
    expect(not made & {("p001", 0), ("p001", 4), ("p002", 0)}, "stickman, sfx:none and on-the-cut label make no cue")
    # pause offset: same p002 element moves with the segment start (pauses live in timing.json)
    later = {"total": 13.4, "segments": [dict(timing["segments"][0], end=6.9, duration=6.9),
                                        dict(timing["segments"][1], start=6.9, speech_start=6.9, end=13.4)]}
    res2 = sfx.derive_cues(later, scenes, words, cfg)
    expect([c["t"] for c in res2["cues"] if c["scene"] == "p002"] == [8.1, 9.9, 11.4],
           "a 1 s longer pause shifts p002 cues by 1 s")
    expect(sfx.derive_cues(timing, scenes, words, dict(cfg, enabled=False))["enabled"] is False, "enabled flag carried")
    # faked motion (ep03): a blink re-shown at successive positions is one entrance, not 6
    seg1 = {"id": "p001", "start": 0.0, "speech_start": 0.0, "speech": 12.0, "end": 12.0, "duration": 12.0}
    blink = [{"type": "spark", "x": 100 + 150 * k, "y": 500, "r": 24, "at": round(2 + 0.25 * k, 2),
              "until": round(2.25 + 0.25 * k, 2)} for k in range(6)]
    hop = [{"type": "spark", "x": 1100, "y": 200 + 220 * k, "r": 26, "at": 6.0 + 2.4 * k,
            "until": 5.6 + 2.4 * (k + 1)} for k in range(2)]                   # 0.4 s handoff gaps
    twins = [{"type": "label", "text": "fish", "x": 300 + 200 * k, "y": 300, "at": 11.0} for k in range(2)]
    one = {"total": 12.0, "segments": [seg1]}
    big = dict(cfg, max_per_scene=99, min_gap_s=0.1)
    els = blink + hop + twins
    r = sfx.derive_cues(one, {"p001": {"elements": els}}, {"p001": 20}, big)
    expect([c["element"] for c in r["cues"]] == [0, 6, 8],
           f"stepping blink / handoff spark / duplicate labels -> 1 cue each: {[c['element'] for c in r['cues']]}")
    els2 = [{"type": "label", "text": "a", "x": 300, "y": 300, "at": 1.0},
            {"type": "label", "text": "b", "x": 300, "y": 500, "at": 1.2},                 # different text
            {"type": "spark", "x": 900, "y": 400, "r": 24, "at": 2.0, "until": 3.0},
            {"type": "spark", "x": 900, "y": 400, "r": 24, "at": 5.0}]                    # back 2 s later
    r = sfx.derive_cues(one, {"p001": {"elements": els2}}, {"p001": 20}, big)
    expect([c["element"] for c in r["cues"]] == [0, 1, 2, 3], "different text, or a re-show after 2 s, still cue")
    # layout check knows the new fields
    seg = {"start": 0, "speech_start": 0, "speech": 3, "duration": 3}
    iss = check_scene("p903", [{"type": "box", "xy": [200, 200, 600, 500], "enter": "slide-sideways"},
                               {"type": "label", "text": "x", "x": 1200, "y": 300, "sfx": "boing"}], seg, 5)
    expect(sum("unknown enter" in i or "unknown sfx" in i for i in iss) == 2, "unknown enter / sfx flagged")
    # slide: off-frame at the start, in place after enter_dur
    el = {"type": "box", "xy": [900, 200, 1400, 600], "enter": "slide-left", "at": 0}
    st0, a0 = frame_state([el], 0.0, seg, 5)
    st1, a1 = frame_state([el], 0.2, seg, 5)
    st2, a2 = frame_state([el], 0.5, seg, 5)
    expect(bounds(st0[0][0])[0] > common.VIDEO["width"] and a0, "slide-left starts beyond the right edge")
    expect(900 < bounds(st1[0][0])[0] < common.VIDEO["width"], "half-way through the slide it is moving in")
    expect(st2[0][0] is el and st2[0][1] == 1.0 and not a2, "after 0.4 s it sits in place, static (cacheable)")
    st, _ = frame_state([dict(el, enter="from-top")], 0.0, seg, 5)
    expect(bounds(st[0][0])[3] < 0, "from-top starts above the frame")
    # mix level: effects sit volume_db under the speech level
    rng = np.random.default_rng(0)
    t = np.arange(sfx.SR * 4) / sfx.SR
    voice = 0.15 * rng.standard_normal(len(t)) * (np.sin(2 * np.pi * 3 * t) > -0.3)   # speech-like bursts
    cues = {"enabled": True, "cues": [{"t": 1.0, "sound": n} for n in ("whoosh",)]}
    mixed, stats = sfx.mix(voice, cues, dict(sfx.DEFAULTS, volume_db=-18.0))
    added = mixed - voice
    rel = sfx.sound_peak_db(added) - sfx.speech_level_db(voice)
    expect(abs(rel + 18) < 0.3, f"whoosh mixed {rel:.1f} dB vs speech (volume_db -18)")
    off, _ = sfx.mix(voice, dict(cues, enabled=False))
    expect(np.array_equal(off, voice), "enabled=false leaves the voice untouched")
    test_sfx_v2()


def test_sfx_v2():
    """2026-11-30: audible defaults (owner heard none at -18 dB), scene/chapter cuts, drops,
    draw-in scribbles, round-robin variants, look-ahead limiter."""
    d = sfx.DEFAULTS
    expect(-10.0 <= d["volume_db"] <= -8.0, f"default level {d['volume_db']} dB vs speech (8-10 dB under)")
    expect(d["min_gap_s"] >= 1.5 and d["max_per_scene"] >= 2, "defaults: sensible gap, >= 2 entrance cues per scene")
    # level at the new default, measured on speech-like noise at a -14 LUFS-ish level
    rng = np.random.default_rng(0)
    t = np.arange(sfx.SR * 6) / sfx.SR
    voice = 0.2 * rng.standard_normal(len(t)) * (np.sin(2 * np.pi * 3 * t) > -0.3)
    for name in sfx.SOUNDS:
        cues = {"enabled": True, "cues": [{"t": 1.0, "sound": name}]}
        mixed, _ = sfx.mix(voice, cues, dict(d, ceiling_dbfs=0.0))
        rel = sfx.sound_peak_db(mixed - voice) - sfx.speech_level_db(voice)
        want = d["volume_db"] + d["trim_db"].get(name, 0.0)
        expect(abs(rel - want) < 0.3, f"{name} mixed {rel:.1f} dB vs speech (target {want})")
    # limiter: sum stays under the ceiling, and audio away from the peak is untouched
    loud = 0.05 * rng.standard_normal(len(t))
    loud[sfx.SR * 3: sfx.SR * 3 + 2000] += 0.95 * np.sin(np.arange(2000) / 4)
    lim, red = sfx.limit(loud, -1.5)
    expect(20 * np.log10(np.abs(lim).max()) <= -1.5 + 1e-6 and red < 0, f"limiter holds -1.5 dBFS (max reduction {red} dB)")
    expect(np.array_equal(lim[: sfx.SR * 2], loud[: sfx.SR * 2]), "limiter leaves audio away from peaks untouched")
    big = {"enabled": True, "cues": [{"t": 1.0 + k * 0.6, "sound": "thud", "variant": k} for k in range(6)]}
    m, st = sfx.mix(voice, big, dict(d, volume_db=0.0))
    expect(st["peak_dbfs"] <= d["ceiling_dbfs"] + 1e-6, f"mix never exceeds the ceiling ({st['peak_dbfs']} dBFS)")
    # variants: round-robin copies differ but stay within ~1 dB
    w = sfx.load_sound("whoosh")
    v1 = sfx.variant(w, 1)
    expect(len(v1) != len(w) and abs(sfx.sound_peak_db(v1) - sfx.sound_peak_db(w)) < 1.5, "variant 2 = pitched copy, ~same level")
    expect(np.array_equal(sfx.variant(w, 0), w), "variant 1 = the stored file")
    # cues: scene cut whoosh, chapter swish, drop thud at landing, scribble/marker draw-ins, round-robin
    segs = [{"id": "p001", "start": 0.0, "speech_start": 0.5, "speech": 9.0, "end": 10.0, "duration": 10.0},
            {"id": "p002", "start": 10.0, "speech_start": 10.0, "speech": 9.0, "end": 20.0, "duration": 10.0},
            {"id": "p003", "start": 20.0, "speech_start": 20.0, "speech": 9.0, "end": 30.0, "duration": 10.0}]
    timing = {"total": 30.0, "segments": segs, "chapters": [{"title": "a", "start": 0.0}, {"title": "b", "start": 20.0}]}
    scenes = {
        "p001": {"elements": [
            {"type": "path", "points": [[100, 500], [900, 500]], "at": 1.0, "dur": 0.8},               # scribble @ 1.5
            {"type": "path", "points": [[100, 600], [140, 600]], "at": 3.5, "dur": 0.1},               # dash: silent
            {"type": "arrow", "from": [200, 200], "to": [800, 200], "color": "accent", "at": 4.0},     # marker @ 4.5
            {"type": "box", "xy": [900, 200, 1400, 600], "enter": "from-top", "enter_dur": 0.4, "at": 6.5}]},  # thud @ 7.38
        "p002": {"elements": [{"type": "label", "text": "x", "x": 300, "y": 300, "at": 3.0}]},           # pop @ 13
        "p003": {"elements": [{"type": "box", "xy": [900, 200, 1400, 600], "enter": "from-right", "at": 3.0,
                               "sfx": "thud"}]}}                                                          # explicit thud lands
    words = {"p001": 20, "p002": 20, "p003": 20}
    r = sfx.derive_cues(timing, scenes, words, dict(d, min_gap_s=1.5, max_per_scene=3))
    got = [(round(c["t"], 2), c["sound"]) for c in r["cues"]]
    want = [(1.5, "scribble"), (4.5, "marker"), (7.38, "thud"), (9.88, "whoosh"), (13.0, "pop"), (19.88, "swish"),
            (23.38, "thud")]
    expect(got == want, f"cut whoosh / chapter swish / drop thud at landing / scribble+marker / dash silent: {got}")
    scr = [c for c in r["cues"] if c["sound"] == "scribble"][0]
    expect(scr["dur"] == 0.8, "scribble is cut to the drawing's dur")
    expect([c["variant"] for c in r["cues"] if c["sound"] == "thud"] == [0, 1], "round-robin variants per sound")
    expect(r["per_minute"] == round(7 / 0.5, 1), "per-minute rate reported")
    two = dict(d, min_gap_s=1.5, max_per_scene=1)
    r1 = sfx.derive_cues(timing, scenes, words, two)
    expect(any(c["type"] == "cut" for c in r1["cues"]) and
           sum(1 for c in r1["cues"] if c["scene"] == "p001" and c["type"] != "cut") == 1,
           "cut cues don't use up the next scene's entrance quota")


def measure_subtitles():
    """Burn the longest real 2-line cue (ep02 captions, 46-char lines) on one frame;
    drawn pixels must be inside SUB_BOX."""
    from PIL import Image, ImageChops
    cue = "On the very first charge, back at the factory,\nelectrons, and the ones on the outside are the"
    W, H = common.VIDEO["width"], common.VIDEO["height"]
    with tempfile.TemporaryDirectory() as d:
        srt, png, bg = Path(d) / "t.srt", Path(d) / "t.png", Path(d) / "bg.png"
        srt.write_text(f"1\n00:00:00,000 --> 00:00:02,000\n{cue}\n")
        style = common.subtitle_force_style()
        common.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", f"color=c=white:s={W}x{H}:d=1", "-frames:v", "1", bg])
        common.run(["ffmpeg", "-y", "-v", "error", "-ss", "0.5", "-f", "lavfi", "-i", f"color=c=white:s={W}x{H}:d=1",
                    "-vf", f"subtitles='{srt}':force_style='{style}'", "-frames:v", "1", png])
        bb = ImageChops.difference(Image.open(png).convert("RGB"), Image.open(bg).convert("RGB")).getbbox()
    print(f"     cue {cue!r}\n     drawn bbox {bb}, SUB_BOX {SUB_BOX}")
    expect(bb is not None and contains(SUB_BOX, bb), "burned 2-line subtitle stays inside SUB_BOX")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--measure", action="store_true", help="also burn one subtitle frame with ffmpeg (run via heavy.sh)")
    a = ap.parse_args()
    test_sub_box()
    test_hook()
    test_logs()
    test_sfx()
    if a.measure:
        measure_subtitles()
    print(f"{len(FAILS)} failures")
    sys.exit(1 if FAILS else 0)


if __name__ == "__main__":
    main()
