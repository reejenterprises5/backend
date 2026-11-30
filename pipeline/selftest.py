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

import common
from check_voice import bad_summary
from prep_script import hook_missing
from render_scenes import SUB_BOX, check_scene, issues_summary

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
    if a.measure:
        measure_subtitles()
    print(f"{len(FAILS)} failures")
    sys.exit(1 if FAILS else 0)


if __name__ == "__main__":
    main()
