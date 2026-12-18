"""Assemble HOSHINO Episode 1: shots + voices + synthesized SFX + music bed -> final MP4s, captions.

All sound is generated here with numpy (free, no licences). Outputs in final/:
  hoshino-ep01.mp4 (burned subtitles), hoshino-ep01-nosubs.mp4, hoshino-ep01.srt, chapters.txt
"""
import json, os, re, subprocess
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly, fftconvolve

HERE = os.path.dirname(os.path.abspath(__file__))
WK = os.path.join(HERE, "work")
FIN = os.path.join(HERE, "final")
SR = 48000
CLIP = "/home/user/backend/anime/samples/akari-detailed/akari-backflip-detailed.mp4"
rng = np.random.default_rng(7)
T = json.load(open(os.path.join(WK, "timeline.json")))
MAN = {v["file"]: v for v in json.load(open(os.path.join(WK, "voice", "manifest.json"))) if v["file"]}
TOTAL = T[-1]["start"] + T[-1]["dur"]
N = int(TOTAL * SR) + SR


# ---------------- helpers ----------------
def t_(d): return np.arange(int(d * SR)) / SR
def noise(d): return rng.standard_normal(int(d * SR))
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, hi], "bandpass", fs=SR, output="sos"), x)
def lp(x, f, o=2): return sosfilt(butter(o, f, "lowpass", fs=SR, output="sos"), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, "highpass", fs=SR, output="sos"), x)
def env(n, a=.01, r=.2):
    e = np.ones(n); A, R = int(a * SR), int(r * SR)
    if A: e[:A] = np.linspace(0, 1, A)
    if R: e[-R:] *= np.linspace(1, 0, R)
    return e
def mixs(*xs):
    n = max(len(x) for x in xs); return sum(np.pad(x, (0, n - len(x))) for x in xs)
def delay(x, t): return np.pad(x, (int(t * SR), 0))
def norm(x, peak=1.0): return x / (np.abs(x).max() + 1e-9) * peak
def add(buf, x, t, g=1.0):
    i = int(t * SR)
    if i >= len(buf): return
    x = x[:len(buf) - i]; buf[i:i + len(x)] += x * g


def reverb(x, size=1.6, wet=.3):
    ir_t = t_(size); ir = rng.standard_normal(len(ir_t)) * np.exp(-ir_t * 6 / size)
    ir = lp(ir, 5000); ir /= np.abs(ir).sum() ** .5 * 8
    y = fftconvolve(x, ir)[:len(x) + len(ir_t)]
    out = np.zeros(len(y)); out[:len(x)] = x * (1 - wet)
    return out + norm(y, np.abs(x).max()) * wet


# ---------------- SFX ----------------
def s_wind(d): x = bp(noise(d), 150, 900); lfo = .55 + .45 * np.sin(2 * np.pi * t_(d) * .23 + rng.random() * 6); return norm(x * lfo) * .35 * env(len(x), .8, .8)
def s_rumble(d): return norm(lp(noise(d), 160)) * .3 * env(int(d * SR), 1, 1)
def bell(f, d=2.5, partials=(1, 2.76, 5.4, 8.93), amp=(1, .5, .25, .12), decay=2.0):
    tt = t_(d); return sum(a * np.sin(2 * np.pi * f * p * tt) * np.exp(-tt * decay * (1 + i)) for i, (p, a) in enumerate(zip(partials, amp)))
def s_chime(d): return norm(mixs(bell(1568, 3), .6 * delay(bell(2093, 2.6), .12))) * .3
def s_hum(d, rise=True):
    tt = t_(d); f = 110 * (1 + (tt / d if rise else 0)); ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(ph) + .4 * np.sin(2 * ph) + .2 * np.sin(3 * ph)) * .18 * env(len(tt), d * .6, .02)
def s_paper(d):
    out = np.zeros(int(d * SR))
    for k in range(int(d * 9)):
        b = bp(noise(.05), 1500, 6000) * np.hanning(int(.05 * SR)); add(out, b, rng.random() * (d - .05), .5 * rng.random())
    return out * .6
def s_tone(d=5): tt = t_(d); return (np.sin(2 * np.pi * 55 * tt) + .5 * np.sin(2 * np.pi * 110.4 * tt) + .2 * np.sin(2 * np.pi * 165 * tt)) * np.exp(-tt * .6) * env(len(tt), .3, 1) * .45
def s_taiko(d=3):
    tt = t_(d); f = 38 + 50 * np.exp(-tt * 18); ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(ph) * np.exp(-tt * 2.2) + .3 * lp(noise(d), 800) * np.exp(-tt * 30)) * .9
def s_birds(d):
    out = np.zeros(int(d * SR))
    for k in range(int(d * 2.5)):
        n = rng.integers(2, 5); t0 = rng.random() * (d - 1)
        for j in range(n):
            tt = t_(.08); f = 3200 + 1400 * np.sin(np.pi * tt / .08) * rng.uniform(.6, 1.2)
            add(out, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.hanning(len(tt)), t0 + j * .11, .12)
    return out
def s_bicycle(d=2): return norm(mixs(bell(2450, 1.2, (1, 1.5, 2.3), (1, .4, .2), 3), delay(bell(2450, 1.0, (1, 1.5, 2.3), (1, .4, .2), 3), .18))) * .25
def step(g=1.0): tt = t_(.12); return (lp(noise(.12), 400) * np.exp(-tt * 40) + .3 * np.sin(2 * np.pi * 70 * tt) * np.exp(-tt * 35)) * g
def s_steps(d, every=.29, g=.5):
    out = np.zeros(int(d * SR)); t = .05
    while t < d - .15: add(out, step(rng.uniform(.7, 1)), t, g); t += every * rng.uniform(.95, 1.05)
    return out
def s_thump(g=1.0): tt = t_(.6); return (lp(noise(.6), 300) * np.exp(-tt * 14) + np.sin(2 * np.pi * 60 * tt) * np.exp(-tt * 10)) * g
def s_school_bell(d=4.5):
    out = np.zeros(int(d * SR))
    for k, f in enumerate([659, 523, 587, 392]): add(out, bell(f, 2.5, decay=1.1), k * .55, .22)
    return out
def s_heartbeat(d):
    out = np.zeros(int(d * SR)); t = .1
    while t < d - .5: add(out, s_thump(.8), t); add(out, s_thump(.55), t + .22); t += .85
    return lp(out, 200) * 1.4
def s_clock(d, g=.25):
    out = np.zeros(int(d * SR)); t = .2
    while t < d: add(out, hp(noise(.015), 2500) * np.hanning(int(.015 * SR)), t, g); t += 1.0
    return out
def s_chalk(d):
    out = np.zeros(int(d * SR))
    for k in range(int(d * 2)): x = bp(noise(.25), 2500, 7000) * (np.abs(np.sin(np.pi * t_(.25) * 18)) ** 2); add(out, x, rng.random() * (d - .3), .12)
    return out
def s_static(d, g=.18):
    x = hp(noise(d), 1500) * (rng.random(int(d * SR)) > .995) * 6 + hp(noise(d), 3000) * .15
    return x * g * env(len(x), .02, .05)
def s_whoosh(d=1.2):
    tt = t_(d); x = noise(d); out = np.zeros_like(x)
    for k in range(8):
        seg = slice(int(k * len(x) / 8), int((k + 1) * len(x) / 8)); f = 300 + 3000 * k / 8
        out[seg] = bp(x, f, f * 2)[seg]
    return out * np.sin(np.pi * tt / d) * .4
def s_scrape(d=.7): tt = t_(d); x = bp(noise(d), 300, 1400) * (1 + np.sin(2 * np.pi * 40 * tt)); return x * env(len(tt), .03, .2) * .35
def s_beeps(d, slow=False):
    out = np.zeros(int(d * SR)); t, per = .1, .45
    while t < d - .1:
        add(out, np.sin(2 * np.pi * 2300 * t_(.07)) * np.hanning(int(.07 * SR)), t, .13); t += per
        if slow: per *= 1.25
    return out
def s_buzz(d): tt = t_(d); x = np.sign(np.sin(2 * np.pi * 120 * tt)) * .03 + np.sin(2 * np.pi * 240 * tt) * .02; return lp(x, 2000) * (1 + .5 * (rng.random(len(tt)) > .998))
def s_knocks(d=2.5):
    out = np.zeros(int(d * SR))
    for k in range(3):
        x = s_thump(.9)[: int(.3 * SR)]; x[:int(.03 * SR)] += hp(noise(.03), 800) * .5; add(out, x, .7 + k * .6)
    return bp(out, 80, 2500) * 1.5

SFX = [  # (keyword regex, fn(dur) )
    (r"wind chime", lambda d: s_chime(d)), (r"glass chime|^chime|, chime|chime,", lambda d: s_chime(d)),
    (r"(?<!chime, )wind(?! chime)", s_wind), (r"traffic", s_rumble), (r"train", lambda d: s_rumble(d) * .6),
    (r"hum rising|rising hum", lambda d: s_hum(min(d, 3))), (r"paper", s_paper), (r"deep resonant tone", lambda d: s_tone()),
    (r"taiko", lambda d: s_taiko()), (r"birds", s_birds), (r"bicycle bell", lambda d: s_bicycle()),
    (r"running footsteps", lambda d: s_steps(d, .29)), (r"^footsteps, wind", lambda d: s_steps(d, .29)),
    (r"footsteps on concrete", lambda d: s_steps(d, .52, .35)), (r"door slam|door bangs", lambda d: s_thump(1.0)),
    (r"school bell", lambda d: s_school_bell()), (r"heartbeat", s_heartbeat), (r"clock ticking, louder", lambda d: s_clock(d, .5)),
    (r"clock ticking(?!, louder)", s_clock), (r"chalk", s_chalk), (r"static", s_static), (r"glassy whoosh", lambda d: mixs(s_whoosh(), s_chime(d) * .5)),
    (r"chair scrape", lambda d: s_scrape()), (r"beeps slow", lambda d: s_beeps(d, True)), (r"crosswalk beeps", s_beeps),
    (r"buzzing", s_buzz), (r"three knocks", lambda d: s_knocks()),
]


# ---------------- music ----------------
NOTE = lambda n: 440 * 2 ** ((n - 69) / 12)
def piano(n, d=2.5, g=.2):
    tt = t_(d); f = NOTE(n)
    x = sum(np.sin(2 * np.pi * f * h * tt) / h ** 1.4 * np.exp(-tt * (1.2 + h * .5)) for h in range(1, 6))
    return x * g * env(len(tt), .005, .3)
def pluck(n, d=2.0, g=.2):
    f = NOTE(n); p = int(SR / f); buf = rng.uniform(-1, 1, p); blocks = []
    for _ in range(int(d * SR) // p + 1):
        blocks.append(buf); buf = .996 * .5 * (buf + np.roll(buf, -1))
    out = np.concatenate(blocks)[:int(d * SR)]
    return lp(out, 3000) * g
def pad(notes, d, g=.07, detune=.004, bright=1200):
    tt = t_(d); x = sum(np.sin(2 * np.pi * NOTE(n) * (1 + s * detune) * tt + rng.random() * 6) for n in notes for s in (-1, 0, 1))
    x = x + .3 * sum(np.sin(4 * np.pi * NOTE(n) * tt) for n in notes)
    return lp(x, bright) * g * env(len(tt), min(1.5, d / 3), min(1.5, d / 3))
CHORDS = {"Am": [57, 60, 64], "F": [53, 57, 60], "C": [48, 55, 64], "G": [55, 59, 62], "Em": [52, 55, 59], "Dm": [50, 53, 57]}

def m_piano_sparse(d):
    out = np.zeros(int(d * SR)); mel = [69, 72, 76, 74, 72, 69, 67, 64]; t, k = .3, 0
    while t < d - .5: add(out, piano(mel[k % len(mel)], 3, .16), t); t += 1.6; k += 1
    return out + pad(CHORDS["Am"], d, .03)
def m_piano_bright(d):
    out = np.zeros(int(d * SR)); prog = ["C", "G", "Am", "F"]; t, k = 0, 0
    while t < d - .2:
        ch = CHORDS[prog[(k // 8) % 4]]; add(out, piano(ch[k % 3] + 12 + (12 if k % 4 == 3 else 0), 1.2, .12), t); t += .25; k += 1
    return out
def m_piano_sad(d):
    out = np.zeros(int(d * SR)); prog = ["Am", "F", "C", "G"]; t, k = 0, 0
    while t < d - .3:
        ch = CHORDS[prog[(k // 4) % 4]]; add(out, piano(ch[k % 3] + 12, 2.5, .12), t); t += .7; k += 1
    return out + pad(CHORDS["Am"], d, .02)
def m_guitar(d):
    out = np.zeros(int(d * SR)); prog = ["G", "Em", "C", "Dm"]; t, k = 0, 0
    while t < d - .3:
        ch = CHORDS[prog[(k // 6) % 4]]; add(out, pluck(ch[[0, 1, 2, 1, 2, 1][k % 6]] + 12, 1.6, .18), t); t += .42; k += 1
    return out
def m_strings_uneasy(d): return pad([45, 52, 53], d, .06, .009, 700) + pad([57, 58], d, .03, .01, 900)
def m_drone(d): return pad([38, 45], d, .09, .003, 400)
def m_strings_sad(d):
    out = np.zeros(int(d * SR)); prog = ["Am", "F", "C", "Em"]; seg = 3.0; t, k = 0, 0
    while t < d: add(out, pad(CHORDS[prog[k % 4]], min(seg + 1.2, d - t + 1), .05, .005, 1500), t); t += seg; k += 1
    return out
def m_drums(d):
    out = np.zeros(int(d * SR)); t, k = 0, 0
    while t < d - .3:
        add(out, s_taiko(.8) * (1 if k % 4 == 0 else .45), t, .5); t += .3; k += 1
    return out + m_drone(d) * .7
def m_theme(d):
    out = np.zeros(int(d * SR)); mel = [69, 72, 76, 79, 77, 76, 72, 74]; t, k = .2, 0
    while t < d - .5: add(out, piano(mel[k % len(mel)], 2.5, .18), t); t += .55; k += 1
    return out + pad(CHORDS["Am"], d, .05) + pad(CHORDS["F"], d, .03)
def m_sting(d): x = pad([45, 52, 57, 64], 4, .09); x[:int(3 * SR)] += s_taiko() * .8; return x
def m_held(d): return pad([69], d, .06, .002, 2000)

MUSIC = [(r"low piano, single", m_piano_sparse), (r"main theme sting", m_sting), (r"bright, bouncy", m_piano_bright),
         (r"soft and sad", m_piano_sad), (r"acoustic guitar", m_guitar), (r"uneasy strings", m_strings_uneasy),
         (r"low drone", m_drone), (r"tense drums", m_drums), (r"sad strings", m_strings_sad), (r"main theme swells|theme outro", m_theme),
         (r"single held note", m_held), (r"cuts out|stops", None)]


def build_audio():
    voice, sfx, mus = np.zeros(N), np.zeros(N), np.zeros(N)
    subs = []
    # music segments: each cue runs until the next cue
    cues = []
    for s in T:
        for m in s["music"]:
            for pat, fn in MUSIC:
                if re.search(pat, m): cues.append((s["start"], fn)); break
    cues.append((TOTAL, None))
    for (t0, fn), (t1, _) in zip(cues, cues[1:]):
        if fn is None: continue
        d = t1 - t0 + (0 if fn is m_sting else 1.0)
        x = fn(min(d, 6.0) if fn is m_sting else d)
        x = x * env(len(x), .05, min(1.5, len(x) / SR / 3))
        x = x / (np.sqrt((x ** 2).mean()) + 1e-9) * 10 ** (-26 / 20)   # same level for every cue
        add(mus, x, t0)
    for s in T:
        t0, d = s["start"], s["dur"]
        if s["type"] == "reuse":   # the backflip clip keeps its own sound
            R = json.load(open(os.path.join(WK, "shots", f"{s['shot']}.json")))
            raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(R["clip_in"]), "-t", str(d), "-i", CLIP, "-f", "f32le",
                                  "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout
            add(voice, np.frombuffer(raw, np.float32).astype(float), t0)
            subs += [(t0 + .5 if s["shot"] == "5.12" else t0 + 1.0, t0 + 2.2 if s["shot"] == "5.12" else t0 + 3.0,
                      "Watch this." if s["shot"] == "5.12" else "Hmph. Too easy.")]
        for line in s["sfx"]:
            for part in [p.strip() for p in re.split(r",| then ", line.lower()) if p.strip()] if "," in line and "wind chime" not in line else [line.lower()]:
                for pat, fn in SFX:
                    if re.search(pat, part):
                        add(sfx, fn(d), t0); break
        for v in s["voice"]:
            x, sr = sf.read(v["file"]); x = x if x.ndim == 1 else x.mean(1)
            x = resample_poly(x, SR, sr) if sr != SR else x
            if s["shot"] == "4.5":   # Ren is cut off mid-word by the vanishing
                x = x[:int((d - v["t"] - .25) * SR)]; x[-int(.01 * SR):] *= np.linspace(1, 0, int(.01 * SR))
            if v["speaker"] == "LANTERN":
                e = np.zeros(len(x) + int(.6 * SR)); e[:len(x)] += x
                for k, dl in enumerate([.11, .23, .37]): e[int(dl * SR):int(dl * SR) + len(x)] += x * (.45 / (k + 1))
                x = reverb(lp(e, 6000), 2.2, .35)
            elif v["vo"]:
                x = reverb(x, 1.0, .18)
            add(voice, norm(x, .8), t0 + v["t"])
            m = MAN[os.path.basename(v["file"])]
            dur = min(m["seconds"], d - v["t"] - .2)
            subs.append((t0 + v["t"], t0 + v["t"] + dur, m["text"]))
    # duck music + ambience under speech
    venv = lp(np.abs(voice), 4, 1); venv = np.clip(venv / (venv.max() * .08 + 1e-9), 0, 1)
    duck = 1 - .7 * venv
    mix = voice * 1.0 + sfx * .45 * (1 - .4 * venv) + mus * duck
    mix = norm(mix[:int(TOTAL * SR)], .95)
    return mix, sorted(subs)


def srt_time(t): h, r = divmod(t, 3600); m, s = divmod(r, 60); return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int(round((s % 1) * 1000)) % 1000:03d}"


def main():
    os.makedirs(FIN, exist_ok=True)
    tmp = os.path.join(WK, "assembly"); os.makedirs(tmp, exist_ok=True)
    # video: reuse segments encoded like the renders, then concat
    lst = []
    for s in T:
        if s["type"] == "reuse":
            R = json.load(open(os.path.join(WK, "shots", f"{s['shot']}.json")))
            out = os.path.join(tmp, f"{s['shot']}.mp4")
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(R["clip_in"]), "-t", str(s["dur"]), "-i", CLIP, "-an",
                            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", "24", "-crf", "18", out], check=True)
        else:
            out = os.path.join(WK, "renders", f"{s['shot']}.mp4")
        lst.append(f"file '{out}'")
    open(os.path.join(tmp, "list.txt"), "w").write("\n".join(lst))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", os.path.join(tmp, "list.txt"), "-c", "copy",
                    os.path.join(tmp, "video.mp4")], check=True)
    mix, subs = build_audio()
    sf.write(os.path.join(tmp, "mix.wav"), mix.astype(np.float32), SR)
    srt = os.path.join(FIN, "hoshino-ep01.srt")
    with open(srt, "w") as f:
        for i, (a, b, txt) in enumerate(subs, 1): f.write(f"{i}\n{srt_time(a)} --> {srt_time(b)}\n{txt}\n\n")
    # chapters from scene starts
    names = {"1": "Cold open", "2": "One day earlier", "3": "The boy on the roof", "4": "The vanishing", "5": "The search",
             "6": "The Lantern", "7": "Cliffhanger"}
    seen, ch = set(), []
    for s in T:
        sc = s["shot"].split(".")[0]
        if sc not in seen:
            seen.add(sc); m, sec = divmod(int(s["start"]), 60); ch.append(f"{m}:{sec:02d} {names.get(sc, 'Scene ' + sc)}")
    open(os.path.join(FIN, "chapters.txt"), "w").write("\n".join(ch) + "\n")
    common = ["-i", os.path.join(tmp, "video.mp4"), "-i", os.path.join(tmp, "mix.wav"), "-map", "0:v", "-map", "1:a",
              "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", "-movflags", "+faststart"]
    subprocess.run(["ffmpeg", "-v", "error", "-y", *common, "-c:v", "copy", os.path.join(FIN, "hoshino-ep01-nosubs.mp4")], check=True)
    style = "FontName=DejaVu Sans,FontSize=20,PrimaryColour=&H00FFFFFF,OutlineColour=&H00202020,BorderStyle=1,Outline=2,Shadow=0,MarginV=36"
    subprocess.run(["ffmpeg", "-v", "error", "-y", *common, "-vf", f"subtitles={srt}:force_style='{style}'", "-c:v", "libx264",
                    "-crf", "19", "-preset", "medium", "-pix_fmt", "yuv420p", os.path.join(FIN, "hoshino-ep01.mp4")], check=True)
    print("done", TOTAL)


if __name__ == "__main__":
    main()
