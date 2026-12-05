#!/usr/bin/env python3
"""Tests for the Ep7 pipeline proposals (fixtures only, no episode data, no network, nothing heavy).
    python3 pipeline/tests/test_ep7_proposals.py"""
import json
import subprocess
import sys
import tempfile
import urllib.error
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import assemble  # noqa: E402
import common  # noqa: E402
import fetch_images  # noqa: E402
import final_check  # noqa: E402
import new_episode  # noqa: E402
import prep_script  # noqa: E402
import selftest_env  # noqa: E402

tmp = Path(tempfile.mkdtemp(prefix="ep7test-"))

# --- 3. chapters vs outro -------------------------------------------------------------------------------------
script_ch = [{"title": "Hook", "start": 0.0}, {"title": "Middle", "start": 46.8}, {"title": "Payoff", "start": 500.0},
             {"title": "Outro", "start": 540.485}]
ch = assemble.build_chapters(script_ch, 0.0, 556.343, 12.0)
assert ch[-1] == (556.343, "Outro") and ch[-2][1] == "Subscribe and what's next", ch   # real outro chapter at 9:16
assert [t for t, _ in ch] == sorted(t for t, _ in ch)
assert assemble.build_chapters(script_ch, 4.5, 556.343, 0.0)[1][0] == 51.3              # no outro: only shifted
assert assemble.build_chapters(script_ch, 0.0, 556.343, 0.0)[-1][1] == "Outro"           # untouched without an outro clip
good = final_check.parse_chapters(["0:00 Hook", "0:47 Middle", "8:20 Payoff", "9:00 Subscribe", "9:16 Outro"])
assert final_check.chapter_problems(good, 556.3) == []
bad = final_check.parse_chapters(["0:00 Hook", "0:47 Middle", "8:20 Payoff", "9:00 Outro"])    # the Ep7 mistake (9:00 vs 9:16)
assert final_check.chapter_problems(bad, 556.3) and "outro starts at 556.3" in final_check.chapter_problems(bad, 556.3)[0]
assert final_check.chapter_problems(bad, None) == []                                       # no outro clip: no outro rule
assert final_check.chapter_problems(final_check.parse_chapters(["0:00 a", "0:00 b"]), None)  # not increasing
assert final_check.chapter_problems(final_check.parse_chapters(["junk"]), None)
assert final_check.parse_chapters(["1:02:03 Long"])[0] == (3723, "Long")

# --- 4. true-peak limiter -------------------------------------------------------------------------------------
hot = tmp / "hot.wav"        # 1 kHz sine at about -0.4 dBFS (the Ep7 situation: -0.3 dBFS)
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "sine=f=1000:d=3:r=48000", "-af", "volume=17.7dB",
                "-ar", "48000", "-ac", "1", hot], check=True)
b0 = common.true_peak_db(hot)
assert b0 is not None and b0 > -0.9, b0
before, after = assemble.limit_true_peak(hot)
assert before > -0.9 and after <= -1.0, (before, after)
assert common.true_peak_db(hot) <= -1.0
quiet = tmp / "quiet.wav"
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "sine=f=500:d=1:r=48000", "-ar", "48000", quiet], check=True)
h = quiet.read_bytes()
assemble.limit_true_peak(quiet)
assert quiet.read_bytes() == h                      # nothing to limit -> file untouched
hot2 = tmp / "hot2.wav"
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "sine=f=1000:d=3:r=48000", "-af", "volume=17.7dB",
                "-ar", "48000", "-ac", "1", hot2], check=True)
aac = tmp / "t.m4a"                                  # AAC overshoots a full-scale sine: the closed loop must still end <= -1.0
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", hot2, "-c:a", "aac", "-b:a", "192k", aac], check=True)
print("plain AAC of the hot sine:", common.true_peak_db(aac), "dBTP")
tp = assemble.aac_safe_limit(hot2)
assert tp <= -1.0, tp
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", hot2, "-c:a", "aac", "-b:a", "192k", aac], check=True)
assert common.true_peak_db(aac) <= -1.0, common.true_peak_db(aac)

# --- 5. script length -----------------------------------------------------------------------------------------
# Ep7: 1430 words at 161 wpm + ~23 s pauses = 9:16 narration; + 12 s outro = 9:28 vs 10:00 target -> must warn now
msg, tot = prep_script.length_problem(1430, 23.5, 161.0, 10, 12.0)
assert msg and "add about" in msg and 9.4 < tot < 9.5, (msg, tot)
words_fit = int(msg.split("about ")[1].split()[0])
assert 60 < words_fit < 120, msg                     # about 12 s of speech at 161 wpm = ~ 90 words
ok_msg, _ = prep_script.length_problem(1430 + words_fit, 23.5, 161.0, 10, 12.0)
assert ok_msg is None
assert "cut about" in prep_script.length_problem(2000, 23.5, 161.0, 10, 12.0)[0]
assert "NOT measured" in prep_script.length_problem(900, 20, 150.0, 10, 12.0, measured=False)[0]
assert prep_script.length_problem(1500, 0, 150.0, 10, 0.0)[0] is None            # exactly on target, no clips
assert prep_script.planned_extras(tmp, {"plan": {"intro": False, "outro": True}})[0] == 0.0
assert prep_script.planned_extras(tmp, {"plan": {"intro": False, "outro": True}})[1] > 0
assert prep_script.planned_extras(tmp, {"plan": {"intro": False, "outro": False}}) == (0.0, 0.0)

# --- 7. brand name / thumbnail ---------------------------------------------------------------------------------
brand = {"name": "", "teaser": "Next time: x", "required_before_final": ["name", "teaser"]}
f, w = final_check.brand_problems(brand, False)
assert f == [] and len(w) == 1 and "brand.name" in w[0]                          # before approval: WARN
f, w = final_check.brand_problems(brand, True)
assert len(f) == 1 and w == []                                                    # after approval: FAIL
assert final_check.brand_problems(dict(brand, name="Chan"), True) == ([], [])
assert final_check.brand_problems(dict(brand, teaser="placeholder"), True)[0]
fd = tmp / "final"; fd.mkdir()
(fd / "thumbnail-a.png").write_bytes(b"x"); (fd / "thumbnail-b.png").write_bytes(b"x")
assert "no choice recorded" in final_check.thumbnail_problem(fd, {})
assert final_check.thumbnail_problem(fd, {"choices": {"thumbnail": {"value": "thumbnail-a.png"}}}) is None
assert final_check.thumbnail_problem(fd, {"approvals": {"final_watch": {"note": "thumbnail A please"}}}) is None
(fd / "thumbnail-b.png").unlink()
assert final_check.thumbnail_problem(fd, {}) is None                              # one thumbnail: nothing to choose
r = subprocess.run([sys.executable, str(Path(common.__file__).parent / "state.py"), "--help"], capture_output=True, text=True)
assert "choose" in r.stdout

# --- 2. fetch_images ------------------------------------------------------------------------------------------
def http_error(code):
    return urllib.error.HTTPError("https://x/", code, "err", {}, None)

fetch_images.MIN_GAP = 0
with mock.patch("urllib.request.urlopen", side_effect=http_error(403)) as m:
    try:
        fetch_images.http_get("https://upload.wikimedia.org/a.jpg", binary=True)
        raise SystemExit("403 must raise Blocked")
    except fetch_images.Blocked as e:
        assert "403" in str(e)
    assert m.call_count == 1                                                      # no retries on a proxy refusal
fetch_images._429[0] = 0
with mock.patch("urllib.request.urlopen", side_effect=http_error(429)) as m, mock.patch("time.sleep") as sl:
    try:
        fetch_images.http_get("https://x/a")
        raise SystemExit("429 x3 must raise Blocked")
    except fetch_images.Blocked as e:
        assert "429" in str(e)
    assert m.call_count == fetch_images.MAX_429 and sum(c.args[0] for c in sl.call_args_list if c.args[0] > 1) <= 20
assert fetch_images.MAX_429 * 1 and True

# whole run through main(): API ok, first download blocked -> second one listed as USE FALLBACK, quick exit
ep = tmp / "epx"; (ep / "work").mkdir(parents=True)
lst = tmp / "images.json"; lst.write_text(json.dumps(["File:A.jpg", {"title": "File:B.jpg", "name": "bee"}]))
api = {"query": {"pages": [
    {"title": "File:A.jpg", "imageinfo": [{"thumburl": "https://u/a.jpg", "url": "https://u/a_full.jpg", "mime": "image/jpeg", "width": 4000,
     "descriptionurl": "https://c/A", "extmetadata": {"LicenseShortName": {"value": "CC BY-SA 4.0"}, "Artist": {"value": "Ann"}}}]},
    {"title": "File:B.jpg", "imageinfo": [{"thumburl": "https://u/b.jpg", "url": "https://u/b_full.jpg", "mime": "image/jpeg", "width": 4000,
     "descriptionurl": "https://c/B", "extmetadata": {"LicenseShortName": {"value": "CC0"}, "Artist": {"value": "Bob"}}}]}]}}
def fake_get(url, tries=5, binary=False):
    if "api.php" in url:
        assert "iiurlwidth=800" in url                                            # default width is 800 now
        return json.dumps(api)
    raise fetch_images.Blocked("HTTP 403 for u (agent proxy)")
cache = tmp / "cache"
with mock.patch.object(fetch_images, "http_get", fake_get), mock.patch.object(fetch_images, "CACHE_DIR", cache), \
        mock.patch.object(fetch_images, "episode_dir", lambda e: ep), mock.patch.object(sys, "argv", ["f", "x", str(lst)]):
    out = tmp / "out.txt"
    with open(out, "w") as fh, mock.patch("sys.stdout", fh):
        try:
            fetch_images.main()
        except SystemExit as e:
            assert e.code == 1
    text = out.read_text()
assert "USE FALLBACK" in text and text.count("USE FALLBACK") == 2 and "NETWORK BLOCKED" in text and "[1/2]" in text, text
assert not list((ep / "work" / "images").glob("*.jpg"))

# local cache first: a cached file with credits is used with no network at all
cache.mkdir()
(cache / "a.jpg").write_bytes(b"JPEGDATA")
(cache / "credits.json").write_text(json.dumps({"a.jpg": {"title": "File:A.jpg", "author": "Ann", "license": "CC BY-SA 4.0",
                                                           "license_url": "", "source_page": "https://c/A"}}))
lst.write_text(json.dumps(["A.jpg"]))
def no_net(*a, **k):
    raise AssertionError("network must not be used for a cached picture")
with mock.patch.object(fetch_images, "http_get", no_net), mock.patch.object(fetch_images, "CACHE_DIR", cache), \
        mock.patch.object(fetch_images, "episode_dir", lambda e: ep), mock.patch.object(sys, "argv", ["f", "x", str(lst)]):
    with open(out, "w") as fh, mock.patch("sys.stdout", fh):
        try:
            fetch_images.main()
        except SystemExit as e:
            assert e.code == 0, out.read_text()
assert (ep / "work/images/a.jpg").read_bytes() == b"JPEGDATA" and "cache" in out.read_text()
assert json.loads((ep / "work/images/credits.json").read_text())["a.jpg"]["author"] == "Ann"

# --- 6. environment self-test -----------------------------------------------------------------------------------
sfx = tmp / "sfx"; sfx.mkdir()
(sfx / "tap.wav").write_text("version https://git-lfs.github.com/spec/v1\noid sha256:abc\nsize 100\n")
assert any("LFS pointer" in b for b in selftest_env.run_checks(sfx))              # pointer file fails loudly
assert subprocess.run([sys.executable, str(Path(selftest_env.__file__)), "--sfx-dir", str(sfx)], capture_output=True).returncode == 1
assert selftest_env.run_checks(common.REPO / "channel" / "sfx") == []
assert any("no SFX" in b for b in selftest_env.run_checks(tmp / "nonexistent"))

# --- 8. new_episode numbering + scratch folders ------------------------------------------------------------------
hist = tmp / "hist.md"
hist.write_text("Ep6 done\nscratch ep12 test\nEpisode 7 retro\nep99 was a test\nEp100 odd\nEp 03 note\n")
assert sorted(new_episode.mentioned_episode_numbers([hist])) == [3, 6, 7]         # scratch lines and >= 50 ignored
eps = tmp / "episodes"; (eps / "ep02-a").mkdir(parents=True); (eps / "ep06-b").mkdir()
with mock.patch.object(new_episode, "EPISODES", eps), mock.patch.object(new_episode, "history_files", lambda: [hist]), \
        mock.patch.object(sys, "argv", ["n", "zz test", "--minutes", "1"]):
    with open(out, "w") as fh, mock.patch("sys.stdout", fh):
        new_episode.main()
assert (eps / "ep08-zz-test" / "state.json").exists(), list(eps.iterdir())        # max(6, mentioned 7) + 1, not 100
with mock.patch.object(new_episode, "EPISODES", eps), mock.patch.object(new_episode, "history_files", lambda: [hist]), \
        mock.patch.object(sys, "argv", ["n", "zz test", "--minutes", "1", "--scratch"]):
    with open(out, "w") as fh, mock.patch("sys.stdout", fh):
        new_episode.main()
sc = eps / "scratch-zz-test"
st = json.loads((sc / "state.json").read_text())
assert st["episode"] is None and (sc / "work/voice").is_dir() and (sc / "final").is_dir()
with mock.patch.object(new_episode, "EPISODES", eps), mock.patch.object(new_episode, "history_files", lambda: [hist]), \
        mock.patch.object(sys, "argv", ["n", "next real", "--minutes", "1"]):
    with open(out, "w") as fh, mock.patch("sys.stdout", fh):
        new_episode.main()
assert (eps / "ep09-next-real").is_dir()                                          # the scratch folder did not take a number

print("test_ep7_proposals: all OK")
