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
"""
import argparse
import re
import sys

from common import CHANNEL, PAUSES, episode_dir, load_json, save_json, log_event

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


# Owner's opening rule (channel/hook-examples.md), matched loosely.
HOOK_BEATS = [
    ("familiar ('...your whole life' / 'every day')",
     [r"\b(whole|entire) life\b", r"\ball (of )?your life\b", r"\bof your life\b", r"\bevery ?day\b", r"\bdaily\b"]),
    ("question ('have you ever wondered...?')",
     [r"\bever (wondered|asked yourself|thought about)\b", r"\bhave you ever\b"]),
    ("myth ('Most people think...')",
     [r"\bmost (people|of us)\b[^.?!]{0,20}\b(think|believe|assume|imagine|picture)", r"\byou (probably|might) think\b"]),
    ("reality ('...but the reality is completely different')",
     [r"\breality\b", r"\btruth is\b", r"\bcompletely different\b", r"\bactually\b"]),
]


def hook_missing(text: str) -> list[str]:
    """Return the hook beats the opening paragraph is missing (empty = hook OK)."""
    t = text.lower().replace("’", "'")
    return [name for name, pats in HOOK_BEATS if not any(re.search(pt, t) for pt in pats)]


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


def host_problems(ep, out) -> list[str]:
    """From character.json's from_episode on, the host must do the intro and outro."""
    char = load_json(CHANNEL / "character.json", {})
    epno = load_json(ep / "state.json", {}).get("episode", 0)
    if not char or not out or epno < char.get("from_episode", 10**9):
        return []
    probs = []
    first_chapter = [p["text"].lower() for p in out if p["chapter"] == out[0]["chapter"]]
    if not any(char["name"].lower() in t for t in first_chapter):
        probs.append(f"intro: the host doesn't introduce herself in the first chapter - add the intro_line from channel/character.json")
    last = out[-1]
    if last["chapter"].strip().lower() != "outro":
        probs.append("outro: the last chapter must be '## Outro' (payoff + outro_line from channel/character.json)")
    outro_text = " ".join(p["text"].lower() for p in out if p["chapter"] == last["chapter"])
    for w in char.get("outro_must_contain", []):
        if w.lower() not in outro_text:
            probs.append(f"outro: missing {w!r} - use the outro_line from channel/character.json")
    return probs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("episode", nargs="?")
    ap.add_argument("--check-hook", metavar="TEXT", help="only check an opening (e.g. the outline's hook) and exit")
    a = ap.parse_args()
    if a.check_hook is not None:
        miss = hook_missing(a.check_hook)
        for m in miss:
            print("WARN hook: missing beat:", m)
        print("hook OK" if not miss else "see channel/hook-examples.md")
        return
    if not a.episode:
        ap.error("episode is required")
    ep = episode_dir(a.episode)
    title, paras = parse((ep / "02-script.md").read_text())
    if not paras:
        sys.exit("no paragraphs found in 02-script.md")

    out, problems = [], []
    miss = hook_missing(paras[0]["text"])
    if miss:  # warn, don't fail: the owner may approve an exception
        problems.append(f"p001: opening lacks the owner's hook beat(s): {', '.join(miss)} - see channel/hook-examples.md")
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

    problems += host_problems(ep, out)
    words = sum(len(p["tts_text"].split()) for p in out)
    save_json(ep / "script.json", {"title": title, "paragraphs": out, "word_count": words,
                                   "estimated_minutes": round(words / 150, 1)})
    print(f"{len(out)} paragraphs, {words} words, ~{words / 150:.1f} min at 150 wpm")
    for pr in problems:
        print("WARN", pr)
    log_event(ep, f"prep_script: {len(out)} paragraphs, {len(problems)} warnings")


if __name__ == "__main__":
    main()
