#!/usr/bin/env python3
"""Step 4: transcribe every voice line back and compare it to the script.

Writes work/voice/qa.json and prints the ids that need regenerating.
Short lines ("They spin.") are checked strictly: any word slip fails them.
Before scoring, both sides are normalised (UK/US spelling, joined/split compounds,
homophones like brake/break, "a hundred and twenty" vs 120). A proper name that
Whisper doesn't hear back is FLAGGED in qa.json (not failed) - the owner's preview
ear is the check for names.

    python3 pipeline/check_voice.py EP [--only p004 p017] [--model small]
"""
import argparse
import difflib
import re
import sys
import wave

from prep_script import tts_text
from common import episode_dir, load_script, log_event, save_json, voice_path
from voice_preview import find_names


def norm(s: str) -> list[str]:
    s = s.lower().replace("’", "'").replace("-", " ")
    s = re.sub(r"[^a-z0-9' ]+", " ", s)
    return s.split()


# --- Normalisation applied to BOTH the script and the transcript before scoring, so the score
# shows real slips, not spelling noise (Episode 3: 13 of 14 non-zero-error lines were noise).
UK_US = {  # irregular UK -> US spellings; regular -ise/-yse/-tre/-our families are handled by rules below
    "grey": "gray", "greys": "grays", "aluminium": "aluminum", "tyre": "tire", "tyres": "tires",
    "kerb": "curb", "programme": "program", "programmes": "programs", "cheque": "check", "plough": "plow",
    "mould": "mold", "defence": "defense", "licence": "license", "offence": "offense", "practise": "practice",
    "storey": "story", "storeys": "stories", "sceptical": "skeptical", "manoeuvre": "maneuver",
    "draught": "draft", "jewellery": "jewelry", "catalogue": "catalog", "dialogue": "dialog", "analogue": "analog",
    "travelled": "traveled", "travelling": "traveling", "traveller": "traveler", "cancelled": "canceled",
    "cancelling": "canceling", "labelled": "labeled", "labelling": "labeling", "modelling": "modeling",
    "modelled": "modeled", "fuelled": "fueled", "fuelling": "fueling", "signalled": "signaled",
    "levelled": "leveled", "totalled": "totaled", "enrol": "enroll", "fulfil": "fulfill", "skilful": "skillful",
    "ageing": "aging", "whilst": "while", "amongst": "among", "towards": "toward", "afterwards": "afterward",
}
OUR = re.compile(r"^(arm|behavi|col|endeav|fav|flav|harb|hon|hum|lab|neighb|od|parl|rig|rum|sav|savi|splend|tum|vap|vig)our")
HOMOPHONES = [  # Whisper picks one spelling of a sound; Kokoro says the sound the same either way
    "brake break", "brakes breaks", "braking breaking", "braked broke",
    "to too two", "for four fore", "one won", "there their they're", "its it's", "your you're",
    "whole hole", "wait weight", "waits weights", "way weigh", "piece peace", "right write rite",
    "know no", "knew new", "hear here", "by buy bye", "see sea", "steel steal", "road rode rowed",
    "sun son", "cell sell", "plane plain", "tail tale", "through threw", "pole poll", "meet meat",
    "flower flour", "higher hire", "allowed aloud", "peak peek", "principal principle",
    "stationary stationery", "cent sent scent", "fair fare", "hours ours", "where ware", "wear ware",
    "rain reign rein", "made maid", "pair pear pare", "bare bear", "board bored", "course coarse",
    "dear deer", "die dye", "heard herd", "lead led", "mail male", "night knight", "not knot",
    "past passed", "real reel", "roll role", "sight site cite", "some sum", "tide tied", "wood would",
]
CANON = {w: grp.split()[0] for grp in HOMOPHONES for w in grp.split()}
NUMBERS = set("""zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen
sixteen seventeen eighteen nineteen twenty thirty forty fifty sixty seventy eighty ninety hundred thousand
million billion trillion""".split())
SCALES = {"hundred", "thousand", "million", "billion", "trillion"}


def spelling(w: str) -> str:
    """One canonical spelling: US over UK, one member of each homophone group."""
    w = UK_US.get(w, w)
    if len(w) >= 5:
        w = re.sub(r"(?<=\w\w)is(e|ed|es|ing|ation|ations|er|ers)$", r"iz\1", w)   # realise -> realize
        w = re.sub(r"(?<=\w\w)ys(e|ed|es|ing)$", r"yz\1", w)                        # analyse -> analyze
        w = re.sub(r"(?<=\w\w)(t|b)re(s?)$", r"\1er\2", w)                          # metre -> meter, fibre
    w = OUR.sub(r"\1or", w)                                                           # colour -> color
    return CANON.get(w, w)


def canonical(words: list[str]) -> list[str]:
    """Numbers: 'a hundred and twenty' == 'one hundred twenty' (Whisper's 120); percent sign forms."""
    out = []
    for i, w in enumerate(words):
        nxt = words[i + 1] if i + 1 < len(words) else ""
        if w == "a" and nxt in SCALES:
            w = "one"
        if w == "and" and out and out[-1] in SCALES and nxt in NUMBERS:
            continue
        if w == "per" and nxt == "cent":
            out.append("percent"); continue
        if w == "cent" and out and out[-1] == "percent":
            continue
        out.append(spelling(w))
    return out


def join_compounds(words: list[str], vocab: set[str]) -> list[str]:
    """'door stop' -> 'doorstop' when the other side has the joined word (see-saw/seesaw, any one/anyone)."""
    out, i = [], 0
    while i < len(words):
        if i + 1 < len(words) and words[i] + words[i + 1] in vocab:
            out.append(words[i] + words[i + 1]); i += 2
        else:
            out.append(words[i]); i += 1
    return out


def compare(expected: str, heard: str, names: list[str] = ()):
    """-> (error ratio, want words, got words, flags). Flags never fail a line; they point the
    inspector at things only the owner's ear can judge (proper names)."""
    want, got = canonical(norm(expected)), canonical(norm(tts_text(heard)))  # Whisper writes digits
    want, got = join_compounds(want, set(got)), join_compounds(got, set(want))
    sm = difflib.SequenceMatcher(None, want, got, autojunk=False)
    err = 1 - sm.ratio()
    flags = []
    got_set = {re.sub(r"'s$", "", g) for g in got}
    for name in names:
        for nw in norm(name):
            nw = spelling(re.sub(r"'s$", "", nw))
            if nw in got_set:
                continue
            heard_as = ""
            if nw in want:
                i = want.index(nw)
                for tag, i1, i2, j1, j2 in sm.get_opcodes():
                    if i1 <= i < i2 and tag != "equal":
                        heard_as = " ".join(got[j1:j2])
                        break
            flags.append(f"name '{nw}' not heard back" + (f" (heard '{heard_as}')" if heard_as else "")
                         + " - owner must hear this line in the preview")
    return err, want, got, flags


def wav_seconds(path) -> float:
    with wave.open(str(path)) as w:
        return w.getnframes() / w.getframerate()


def load_16k(path):
    """Decode with ffmpeg (avoids PyAV version clashes inside faster-whisper)."""
    import subprocess
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "s16le", "-ac", "1", "-ar", "16000", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("episode")
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--model", default="small")
    ap.add_argument("--max-error", type=float, default=0.08, help="word error ratio allowed on normal lines")
    a = ap.parse_args()

    ep = episode_dir(a.episode)
    script = load_script(ep)
    from faster_whisper import WhisperModel
    model = WhisperModel(a.model, device="cpu", compute_type="int8", cpu_threads=4)

    qa_path = ep / "work" / "voice" / "qa.json"
    import json
    results = json.loads(qa_path.read_text()) if qa_path.exists() else {}
    names = find_names(script["paragraphs"])
    bad, flagged = [], 0
    for p in script["paragraphs"]:
        if a.only and p["id"] not in a.only:
            continue
        path = voice_path(ep, p["id"])
        if not path.exists():
            results[p["id"]] = {"ok": False, "reason": "missing"}; bad.append(p["id"]); continue
        segs, _ = model.transcribe(load_16k(path), language="en", beam_size=5)
        heard = " ".join(s.text for s in segs).strip()
        err, want, got, flags = compare(p["tts_text"], heard, names.get(p["id"], []))
        dur = wav_seconds(path)
        wps = len(want) / dur if dur else 0
        reasons = []
        short = len(want) <= 4
        if short and want != got:
            reasons.append("short line mismatch")
        elif err > a.max_error:
            reasons.append(f"word error {err:.0%}")
        if dur and (wps > 4.2 or wps < 1.2):
            reasons.append(f"odd pace {wps:.1f} words/s (rushed, dragged or garbled)")
        if dur > 3 and len(want) <= 4:
            reasons.append("short line is too long - probably extra sounds")
        ok = not reasons
        results[p["id"]] = {"ok": ok, "expected": p["tts_text"], "heard": heard, "error": round(err, 3),
                            "seconds": round(dur, 2), "reasons": reasons, "flags": flags}
        print(f"{p['id']} {'OK ' if ok else 'BAD'} {err:5.1%} {dur:5.1f}s  {'; '.join(reasons)}"
              + (f"  FLAG {'; '.join(flags)}" if flags else ""))
        flagged += bool(flags)
        if not ok:
            bad.append(p["id"])
    save_json(qa_path, results)
    log_event(ep, f"check_voice: {len(bad)} lines need regenerating, {flagged} name flags")
    if flagged:
        print(f"{flagged} line(s) with a name Whisper did not hear back - see 'flags' in qa.json;"
              " they must be in the owner preview (Claude cannot hear audio)")
    if bad:
        print("REGENERATE:", " ".join(bad))
        sys.exit(2)
    print("all lines pass")


if __name__ == "__main__":
    main()
