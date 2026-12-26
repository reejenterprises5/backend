"""Real time of every spoken word (from the final voice), so drawings land on the word.

Writes work/word-times.json: {pid: [start second of each script word]}. Run once, through heavy.sh."""
import difflib
import json
import re
import sys
from pathlib import Path

EP = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(EP.parent.parent / "pipeline"))
from check_voice import load_16k  # noqa: E402
from faster_whisper import WhisperModel  # noqa: E402


def norm(w):
    return re.sub(r"[^a-z0-9']", "", w.lower())


model = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=4)
timing = {s["id"]: s for s in json.load(open(EP / "work/timing.json"))["segments"]}
out, weak = {}, []
for p in json.load(open(EP / "script.json"))["paragraphs"]:
    pid, want = p["id"], [norm(w) for w in p["tts_text"].split()]
    segs, _ = model.transcribe(load_16k(EP / f"work/voice/{pid}.wav"), language="en", beam_size=3, word_timestamps=True)
    heard = [(norm(w.word), w.start) for s in segs for w in s.words]
    known = {0: 0.0, len(want): timing[pid]["speech"]}
    for a, b, n in difflib.SequenceMatcher(None, want, [h[0] for h in heard], autojunk=False).get_matching_blocks():
        for i in range(n):
            known[a + i] = heard[b + i][1]
    if len(known) - 1 < 0.85 * len(want):
        weak.append((pid, len(known) - 1, len(want)))
    ks = sorted(known)
    times, last = [], 0.0
    for i in range(len(want)):
        lo = max(k for k in ks if k <= i)
        hi = min(k for k in ks if k >= i)
        t = known[lo] if hi == lo else known[lo] + (known[hi] - known[lo]) * (i - lo) / (hi - lo)
        last = max(last, t)
        times.append(round(last, 2))
    out[pid] = times
json.dump(out, open(EP / "work/word-times.json", "w"))
print("done", len(out), "weak:", weak)
