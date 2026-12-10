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

Outline step (no episode needed): the same speech estimate as the Short length guard,
    python3 pipeline/prep_script.py --estimate "hook words ..."    (or a path to a text file)
"""
import argparse
import re
import sys

from common import (HOOK_MAX_SECONDS, LEAD_IN, PAUSES, SHORT_MAX_SECONDS, SHORT_MAX_WORDS, SPEECH_SPS_ESTIMATE,
                    SPEECH_WPS_ESTIMATE, SYLLABLES_PER_WORD_WARN, episode_dir, is_vertical, log_event, save_json,
                    speech_estimate)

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
    ap.add_argument("episode", nargs="?")
    ap.add_argument("--estimate", metavar="TEXT_OR_FILE",
                    help="print the speech estimate for some words (outline step) and exit; numbers are converted first")
    a = ap.parse_args()
    if a.estimate is not None:
        estimate(a.estimate)
        return
    if not a.episode:
        ap.error("episode is required (or use --estimate)")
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
    save_json(ep / "script.json", {"title": title, "paragraphs": out, "word_count": words,
                                   "estimated_minutes": round(words / 150, 1)})
    print(f"{len(out)} paragraphs, {words} words, ~{words / 150:.1f} min at 150 wpm")
    vertical = is_vertical(ep)
    if vertical:
        pauses = sum(p["pause_after"] for p in out)
        est = [speech_estimate(p["tts_text"]) for p in out]
        syl = sum(e[2] for e in est)
        by_words, by_syl = words / SPEECH_WPS_ESTIMATE, syl / SPEECH_SPS_ESTIMATE
        speech = max(by_words, by_syl)
        predicted = LEAD_IN + speech + pauses
        print(f"vertical Short: predicted ~{predicted:.1f}s = lead-in {LEAD_IN} + ~{speech:.1f}s speech + pauses {pauses:.1f}s; "
              f"speech = the higher of {words} words / {SPEECH_WPS_ESTIMATE} = {by_words:.1f}s and "
              f"{syl} syllables / {SPEECH_SPS_ESTIMATE} = {by_syl:.1f}s ({syl / max(words, 1):.2f} syllables/word)")
        if words > SHORT_MAX_WORDS:
            problems.append(f"Short budget: {words} words > {SHORT_MAX_WORDS} (incl. CTA) - cut {words - SHORT_MAX_WORDS}")
        if predicted > SHORT_MAX_SECONDS:
            problems.append(f"Short length: predicted ~{predicted:.1f}s > {SHORT_MAX_SECONDS:.0f}s - trim words or pauses")
        if syl / max(words, 1) > SYLLABLES_PER_WORD_WARN:
            problems.append(f"long words: {syl / words:.2f} syllables/word > {SYLLABLES_PER_WORD_WARN} (Ep 7/8: 1.33, "
                            f"Ep 9: 1.50 ran 2.5 s longer) - the voice will take ~{by_syl:.1f}s, not {by_words:.1f}s")
        hook = LEAD_IN + est[0][0] + out[0]["pause_after"]
        print(f"hook p001: ~{hook:.1f}s on screen = lead-in {LEAD_IN} + ~{est[0][0]:.1f}s speech ({est[0][1]} words, "
              f"{est[0][2]} syllables) + pause {out[0]['pause_after']}s")
        if hook > HOOK_MAX_SECONDS:
            problems.append(f"hook p001: predicted ~{hook:.1f}s on screen > {HOOK_MAX_SECONDS:.0f}s - shorten it "
                            f"(estimate errs long: Ep 7 hook predicted 13.7s, was 11.7s; Ep 9 14.2s, was 12.8s)")
    for pr in problems:
        print("WARN", pr)
    log_event(ep, f"prep_script: {len(out)} paragraphs, {len(problems)} warnings")


def estimate(src: str):
    """Outline step: the same numbers prep_script uses for the Short guard (not 3.0 words/s)."""
    from pathlib import Path
    text = Path(src).read_text() if len(src) < 300 and Path(src).is_file() else src
    sec, words, syl = speech_estimate(tts_text(text))
    print(f"{words} words, {syl} syllables ({syl / max(words, 1):.2f}/word): ~{sec:.1f}s speech = the higher of "
          f"words / {SPEECH_WPS_ESTIMATE} = {words / SPEECH_WPS_ESTIMATE:.1f}s and syllables / {SPEECH_SPS_ESTIMATE} = "
          f"{syl / SPEECH_SPS_ESTIMATE:.1f}s. On screen add lead-in {LEAD_IN}s (first line) + pause_after.")


if __name__ == "__main__":
    main()
