#!/usr/bin/env python3
"""Tests for the Ep8 pipeline proposals (fixtures only, no network, nothing heavy).
    python3 pipeline/tests/test_ep8_proposals.py"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import assemble  # noqa: E402
import common  # noqa: E402
import final_check  # noqa: E402
import prep_script  # noqa: E402
import selftest_env  # noqa: E402

REPO = Path(__file__).resolve().parent.parent.parent
tmp = Path(tempfile.mkdtemp(prefix="ep8test-"))

# --- 1. LFS pointers anywhere under channel/ --------------------------------------------------------------------
ch = tmp / "channel"
(ch / "sfx").mkdir(parents=True)
(ch / "intro.mp4").write_bytes(b"version https://git-lfs.github.com/spec/v1\noid sha256:abc\nsize 1\n")
(ch / "outro.mp4").write_bytes(b"\x00\x00\x00\x18ftypmp42" + b"x" * 3000)           # real-looking media
(ch / "notes.md").write_text("notes: mention version https://git-lfs mid-text")   # not a pointer
found = [f.name for f in selftest_env.lfs_pointers(ch)]
assert found == ["intro.mp4"], found
bad = selftest_env.run_checks(REPO / "channel" / "sfx", ch)
assert any("intro.mp4" in b and "git lfs pull" in b for b in bad), bad
assert not selftest_env.lfs_pointers(REPO / "channel"), "the real channel/ folder has LFS pointer files: run `git lfs pull --include \"channel/*\"`"
assert "channel/*" in (REPO / "pipeline" / "setup_env.sh").read_text()

# --- 3/10. state.py: note, failure reason, attempts, delivered prints commit and branch -------------------------
ep = REPO / "episodes" / "scratch-zz-ep8test"
subprocess.run([sys.executable, str(REPO / "pipeline/new_episode.py"), "zz ep8test", "--minutes", "1", "--scratch"],
               check=True, capture_output=True)
try:
    def st(*a):
        return subprocess.run([sys.executable, str(REPO / "pipeline/state.py"), ep.name, *a], capture_output=True, text=True)
    assert st("note", "outline v1 shown").returncode == 0
    st("step", "assembly", "running")
    st("step", "assembly", "failed", "--reason", "LFS pointer intro.mp4")
    st("step", "assembly", "running")
    r = st("step", "delivered", "done")
    assert r.returncode == 0 and "delivered: commit" in r.stdout and "branch" in r.stdout, r.stdout + r.stderr
    state = json.loads((ep / "state.json").read_text())
    msgs = [e["msg"] for e in state["log"]]
    assert "NOTE: outline v1 shown" in msgs, msgs
    assert any("failed - reason: LFS pointer intro.mp4" in m for m in msgs), msgs
    assert any("attempt 2; previous status: failed" in m for m in msgs), msgs
    st("step", "assembly", "failed")
    assert any("reason: (none given" in e["msg"] for e in json.loads((ep / "state.json").read_text())["log"])
finally:
    import shutil
    shutil.rmtree(ep, ignore_errors=True)

# --- 4. rolling wpm + margin -----------------------------------------------------------------------------------
e = common.update_wpm_entry({"wpm": 161.0, "episode": "ep07", "measured": "2026-12-05"},
                            {"wpm": 168.4, "words": 1531, "speech_seconds": 545.6, "episode": "ep08", "measured": "2026-12-06"})
assert e["wpm"] == 164.7 and e["last_wpm"] == 168.4 and len(e["history"]) == 2, e
e2 = common.update_wpm_entry(e, {"wpm": 170.0, "words": 1, "speech_seconds": 1, "episode": "ep08", "measured": "2026-12-06"})
assert len(e2["history"]) == 2 and e2["wpm"] == round((161 + 170) / 2, 1), e2             # same episode replaces itself
e3 = e2
for i in range(4):
    e3 = common.update_wpm_entry(e3, {"wpm": 150.0 + i, "words": 1, "speech_seconds": 1, "episode": f"x{i}", "measured": "d"})
assert len(e3["history"]) == common.WPM_WINDOW and e3["wpm"] == 152.0, e3
assert common.update_wpm_entry(None, {"wpm": 100.0, "words": 1, "speech_seconds": 1, "episode": "a", "measured": "d"})["wpm"] == 100.0
# margin: a short draft (1400 words), 168.4 wpm, pauses ~30 s, outro 12 s, target 10 min
msg, total = prep_script.length_problem(1400, 30, 168.4, 10, 12.0)
assert msg and "add about" in msg and "target +2%" in msg, msg
fit = int(msg.split("~")[1].split(" ")[0])
assert abs(fit - round((10 * 1.02 * 60 - 12 - 30) / 60 * 168.4)) <= 1
assert prep_script.length_problem(fit, 30, 168.4, 10, 12.0)[0] is None                    # following the advice is clean
assert prep_script.length_problem(fit, 30, 168.4, 10, 12.0)[1] > 10.0                    # and lands slightly over target

# --- 8. SFX density ---------------------------------------------------------------------------------------------
per_min, warn = assemble.sfx_density(20, 576.0 - 12)
assert warn is None and 2.0 < per_min < 2.3
per_min, warn = assemble.sfx_density(40, 564.0)
assert warn and "per minute" in warn and per_min > 3
assert assemble.sfx_density(0, 0)[0] == 0 and assemble.sfx_density(3, 60)[1] is None     # exactly 3/min is not above

# --- 9. teaser on screen and in captions -------------------------------------------------------------------------
teaser = "Next time: how can adding sound make things quieter?"
srt = "1\n00:09:00,000 --> 00:09:04,000\nNext time, how can adding sound make\nthings quieter?\n\n"
on_screen = {"p030": {"elements": [{"type": "title_card", "text": "Next time:\nhow can adding sound\nmake things quieter?"}]}}
assert final_check.teaser_problem(teaser, on_screen, srt) and "both on screen" in final_check.teaser_problem(teaser, on_screen, srt)
assert final_check.teaser_problem(teaser, {"p001": {"elements": [{"type": "label", "text": "terminal"}]}}, srt) is None   # captions only
assert final_check.teaser_problem(teaser, on_screen, "1\n00:00:01,000 --> 00:00:03,000\nHello there friends\n") is None  # screen only
assert final_check.teaser_problem("", {"p1": {"elements": [{"type": "text", "text": "Next time: lens focus tricks"}]}},
                                  "1\n00:00:01,000 --> 00:00:03,000\nNext time lens focus tricks\n")   # on-screen 'Next time' text alone
assert final_check.teaser_problem("", {}, srt) is None
print("test_ep8_proposals: all OK")
