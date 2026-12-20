#!/usr/bin/env python3
"""Parse an approved 02-script.md into script.json for voice + visuals.

Script format (written by the scriptwriter agent):

    # Episode title
    ## Chapter title
    Paragraph of narration. One paragraph = one voice file = one scene.
    Visual: what is on screen while this paragraph plays.
    Pause: 1.2            (optional, seconds of silence after this paragraph)

Numbers are converted to words for TTS ("1831" -> "eighteen thirty-one");
any digits that remain are reported so the writer can fix them by hand.

Length estimate: words at the episode voice's measured pace (VOICE_WPM) + the lead-in,
the pause after every line and the end hold (the same values build_timing.py uses).
Shorts (short_vertical) WARN above 55 s. `--wpm N` overrides the pace.
"""
import argparse
import math
import re
import sys

from common import PAUSES, episode_dir, episode_format, log_event, save_json, voice_config

# Measured speaking pace (words per minute of speech, from voice QA). Not voice settings:
# only used for the length estimate. Keyed by the voice the episode will use.
VOICE_WPM = {
    "elevenlabs:Adam - Dominant, Firm": 154,   # ep14 143 w / 55.6 s, ep15 133 w / 51.9 s
    "kokoro:am_adam": 150,                     # ep13 (speed 0.85)
    "kokoro:af_heart": 150,                    # long-video default assumption
}
DEFAULT_WPM = 150
LEAD_IN = 0.5          # build_timing.py --lead-in default
SHORT_MAX_S = 55.0


def episode_voice(ep) -> str:
    """The voice this episode will be read with (channel/voice/config.json; read only)."""
    fmt = episode_format(ep)
    cfg = voice_config(fmt)
    if fmt == "short_vertical" and "elevenlabs_shorts" in cfg:
        return "elevenlabs:" + cfg["elevenlabs_shorts"].get("voice_name", "?")
    eng = cfg.get("engine", "kokoro")
    return f"{eng}:{cfg.get(eng, {}).get('voice', '?')}"

ONES = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()


def under_100(n: int) -> str:
    if n < 20:
        return ONES[n]
    t, o = divmod(n, 10)
    return TENS[t] + ("-" + ONES[o] if o else "")


def under_1000(n: int) -> str:
    h, r = divmod(n, 100)
    parts = []
    if h:
        parts.append(ONES[h] + " hundred")
    if r or not h:
        parts.append(under_100(r))
    return " ".join(parts)


def cardinal(n: int) -> str:
    if n < 0:
        return "minus " + cardinal(-n)
    if n < 1000:
        return under_1000(n)
    out = []
    for value, name in ((10**12, "trillion"), (10**9, "billion"), (10**6, "million"), (1000, "thousand")):
        if n >= value:
            q, n = divmod(n, value)
            out.append(f"{under_1000(q) if q < 1000 else cardinal(q)} {name}")
    if n:
        out.append(under_1000(n))
    return " ".join(out)


def year(n: int) -> str:
    if 2000 <= n <= 2009:
        return cardinal(n)
    hi, lo = divmod(n, 100)
    if lo == 0:
        return f"{under_100(hi)} hundred"
    return f"{under_100(hi)} {'oh-' + ONES[lo] if lo < 10 else under_100(lo)}"


def ordinal(n: int) -> str:
    w = cardinal(n)
    irregular = {"one": "first", "two": "second", "three": "third", "five": "fifth", "eight": "eighth", "nine": "ninth", "twelve": "twelfth"}
    last = re.split(r"[ -]", w)[-1]
    if last in irregular:
        return w[: -len(last)] + irregular[last]
    if last.endswith("y"):
        return w[:-1] + "ieth"
    return w + "th"


def number_words(m: re.Match) -> str:
    raw = m.group(0)
    if re.fullmatch(r"\d+(st|nd|rd|th)", raw):
        return ordinal(int(re.sub(r"\D", "", raw)))
    pct = raw.endswith("%")
    raw = raw.rstrip("%")
    s = raw.replace(",", "")
    if "." in s:
        whole, frac = s.split(".", 1)
        w = f"{cardinal(int(whole or 0))} point {' '.join(ONES[int(d)] for d in frac)}"
    else:
        n = int(s)
        w = year(n) if (1100 <= n <= 2099 and "," not in raw and len(s) == 4) else cardinal(n)
    return w + (" percent" if pct else "")


NUM_RE = re.compile(r"\d+(?:st|nd|rd|th)\b|\d{1,3}(?:,\d{3})+(?:\.\d+)?%?|\d+(?:\.\d+)?%?")


def tts_text(text: str) -> str:
    t = text
    t = re.sub(r"\$(\d[\d,\.]*)", lambda m: m.group(1) + " dollars", t)
    t = NUM_RE.sub(number_words, t)
    t = t.replace("&", " and ").replace("—", ", ").replace("–", ", ")
    t = re.sub(r"\s+", " ", t).strip()
    return t


def parse(md: str):
    title, chapter = None, "Intro"
    paras, buf, pending = [], [], {}

    def flush():
        nonlocal buf, pending
        if buf:
            paras.append({"chapter": chapter, "text": " ".join(buf).strip(), **pending})
        buf, pending = [], {}

    for line in md.splitlines():
        s = line.strip()
        if s.startswith("<!--"):
            continue
        if s.startswith("# ") and title is None:
            title = s[2:].strip(); continue
        if s.startswith("## "):
            flush(); chapter = re.sub(r"^chapter\s*\d*[:.]?\s*", "", s[3:].strip(), flags=re.I) or s[3:].strip(); continue
        m = re.match(r"^>?\s*\**visual\**\s*:\s*(.*)", s, re.I)
        if m:
            pending["visual"] = m.group(1).strip(); flush(); continue
        m = re.match(r"^pause\s*:\s*([\d.]+)", s, re.I)
        if m:
            if paras:
                paras[-1]["pause"] = float(m.group(1))
            continue
        if not s:
            flush(); continue
        buf.append(s)
    flush()
    return title, paras


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("episode")
    ap.add_argument("--wpm", type=float, help="speaking pace for the length estimate (default: per voice)")
    a = ap.parse_args()
    ep = episode_dir(a.episode)
    title, paras = parse((ep / "02-script.md").read_text())
    if not paras:
        sys.exit("no paragraphs found in 02-script.md")

    out, problems = [], []
    for i, p in enumerate(paras, 1):
        pid = f"p{i:03d}"
        tts = tts_text(p["text"])
        last_in_chapter = i == len(paras) or paras[i]["chapter"] != p["chapter"]
        if "pause" in p:
            pause = p["pause"]
        elif i == len(paras):
            pause = PAUSES["final"]
        elif last_in_chapter:
            pause = PAUSES["chapter_end"]
        elif p["text"].rstrip().endswith("?"):
            pause = PAUSES["question"]
        else:
            pause = PAUSES["default"]
        if re.search(r"\d", tts):
            problems.append(f"{pid}: digits left after conversion: {tts!r}")
        if not p.get("visual"):
            problems.append(f"{pid}: missing Visual note")
        if len(tts.split()) <= 3:
            problems.append(f"{pid}: very short line ({tts!r}) - voice QA will watch it closely; consider merging")
        out.append({"id": pid, "chapter": p["chapter"], "text": p["text"], "tts_text": tts,
                    "visual": p.get("visual", ""), "pause_after": pause})

    words = sum(len(p["tts_text"].split()) for p in out)
    voice = episode_voice(ep)
    wpm = a.wpm or VOICE_WPM.get(voice, DEFAULT_WPM)
    speech = words / wpm * 60
    gaps = LEAD_IN + sum(p["pause_after"] for p in out)
    est = speech + gaps
    save_json(ep / "script.json", {"title": title, "paragraphs": out, "word_count": words,
                                   "estimated_minutes": round(est / 60, 1), "estimated_seconds": round(est, 1),
                                   "estimate_wpm": wpm})
    print(f"{len(out)} paragraphs, {words} words, ~{est:.1f} s (~{est / 60:.1f} min): {speech:.1f} s speech at "
          f"{wpm:g} wpm ({voice}) + {gaps:.1f} s lead-in, line gaps and end hold")
    if episode_format(ep) == "short_vertical" and est > SHORT_MAX_S:
        cut = math.ceil((est - SHORT_MAX_S) * wpm / 60)
        problems.append(f"Short estimate {est:.1f} s is over {SHORT_MAX_S:.0f} s - cut about {cut} words "
                        f"(target 50-55 s)")
    for pr in problems:
        print("WARN", pr)
    log_event(ep, f"prep_script: {len(out)} paragraphs, {len(problems)} warnings")


if __name__ == "__main__":
    main()
