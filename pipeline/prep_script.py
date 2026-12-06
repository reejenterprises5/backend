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

from common import CHANNEL, PAUSES, load_json, stream_duration, episode_dir, episode_voice, known_wpm, load_state, save_json, log_event, voice_label, wpm_key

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


LENGTH_TOLERANCE = 0.05    # warn when the estimated final video is more than 5% off target_minutes
CLIP_SECONDS = {"intro": 4.5, "outro": 12.0}


def planned_extras(ep, state) -> tuple[float, float]:
    """(intro seconds, outro seconds) planned for the final video: state.json plan, else channel/brand.json use_intro/use_outro.
    target_minutes counts the WHOLE video, so the narration must be sized to target minus these."""
    brand = load_json(CHANNEL / "brand.json", {}) or {}
    plan = state.get("plan") or {}
    out = []
    for name in ("intro", "outro"):
        if plan.get(name, brand.get(f"use_{name}")):
            clip = CHANNEL / f"{name}.mp4"
            out.append(float(stream_duration(clip, "v") or CLIP_SECONDS[name]) if clip.exists() else CLIP_SECONDS[name])
        else:
            out.append(0.0)
    return out[0], out[1]


LENGTH_MARGIN = 0.02   # word suggestions aim 2% ABOVE the target: a short cut costs more than a few seconds over (Ep8: 23 s short)


def length_problem(words, pauses, wpm, target_min, extras_s, measured=True, tol=LENGTH_TOLERANCE, margin=LENGTH_MARGIN):
    """(warning or None, estimated final minutes). Ep7: 9:28 final vs 10:00 target went unwarned (outro not counted,
    10% tolerance, wpm unmeasured)."""
    total_s = words / wpm * 60 + pauses + extras_s
    total_min = total_s / 60
    diff = (total_min - target_min) / target_min
    if abs(diff) <= tol:
        return None, total_min
    fit = int(round((target_min * (1 + margin) * 60 - extras_s - pauses) / 60 * wpm))
    delta = fit - words
    return (f"length: estimated final video {total_min:.1f} min is {diff:+.0%} vs target {target_min:g} min "
            f"(narration {words} words + {extras_s:.0f} s intro/outro clips): "
            f"{'add' if delta > 0 else 'cut'} about {abs(delta)} words (~{fit} words aim at target +{margin:.0%} at {wpm:.0f} wpm"
            f"{'' if measured else ', wpm NOT measured for this voice'})"), total_min


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("episode")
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
    wpm, measured = known_wpm(voice)
    pauses = sum(p["pause_after"] for p in out) + 0.5   # + lead-in
    est_min = (words / wpm * 60 + pauses) / 60          # narration incl. pauses, without intro/outro
    st = load_state(ep)
    intro_s, outro_s = planned_extras(ep, st)
    target = st.get("target_minutes")
    total_min = est_min + (intro_s + outro_s) / 60
    save_json(ep / "script.json", {"title": title, "paragraphs": out, "word_count": words,
                                   "estimated_minutes": round(est_min, 1), "wpm_used": wpm, "wpm_measured": measured,
                                   "voice": wpm_key(voice), "target_includes_intro_outro": True,
                                   "intro_seconds": intro_s, "outro_seconds": outro_s,
                                   "estimated_total_minutes": round(total_min, 1)})
    print(f"{len(out)} paragraphs, {words} words, ~{est_min:.1f} min narration at {wpm:.0f} words/min "
          f"({'measured for' if measured else 'NOT measured for, default 150 wpm;'} {voice_label(voice)})")
    if target:
        msg, total_min = length_problem(words, pauses, wpm, target, intro_s + outro_s, measured)
        print(f"~{total_min:.1f} min final video = narration {est_min:.1f} min + intro {intro_s:.0f} s + outro {outro_s:.0f} s "
              f"(target {target:g} min counts the whole video; pauses total {pauses:.0f} s)")
        if msg:
            problems.append(msg)
    for pr in problems:
        print("WARN", pr)
    log_event(ep, f"prep_script: {len(out)} paragraphs, {len(problems)} warnings")


if __name__ == "__main__":
    main()
