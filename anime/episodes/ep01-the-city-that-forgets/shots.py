"""Episode 1 shot plan: every script shot -> a render recipe for anime/engine/shot_render.py.

Durations: the script's length, stretched if the recorded lines need more (lines start 0.35 s in, 0.3 s gaps,
0.6 s tail). Writes work/shots/<id>.json and work/timeline.json (shot order, durations, voice placements, SFX).
"""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
WK = os.path.join(HERE, "work")
AS = os.path.join(WK, "assets")
VOICE = json.load(open(os.path.join(WK, "voice", "manifest.json")))
DET = "/home/user/backend/anime/samples/akari-detailed"

bg = lambda i: os.path.join(AS, "bg", f"{i}.png")
dp = lambda i: os.path.join(AS, "bg", f"{i}_depth.png")
sp = lambda i: os.path.join(AS, "sprites", f"{i}.png")
pt = lambda i: os.path.join(AS, "portraits", i)
pr = lambda i: os.path.join(AS, "props", f"{i}.png")
RUN = [sp(f"akari_run{i:02d}") for i in range(1, 7)]
WALK = [sp(f"ren_walk{i:02d}") for i in range(1, 7)]

NIGHT = {"bright": .78, "tint": [.85, .9, 1.08], "vignette": .5}
NIGHT_CH = {"bright": .82, "tint": [.84, .9, 1.06]}
DAY = {"vignette": .25}
WARM = {"tint": [1.08, .98, .86], "vignette": .35}
WARM_CH = {"tint": [1.06, .98, .88]}
DUSK = {"tint": [1.05, .92, .95], "vignette": .4}
DUSK_CH = {"tint": [1.04, .9, .92], "bright": .92}


def cam(d, x0=0, x1=0, z0=1.0, z1=1.04, y0=0, y1=0, dolly=.0):
    return [[0, x0, y0, z0, 0], [d, x1, y1, z1, dolly]]


def ch(frames, x, y, h, **kw):
    frames = frames if isinstance(frames, list) else [frames]
    path = kw.pop("path", None) or [[0, x, y, h], [99, x, y, h]]
    return dict(frames=frames, path=path, **kw)


def stage(b, chars=(), **kw):
    return dict(type="stage", bg=bg(b), depth=dp(b), chars=list(chars), **kw)


def close(p, **kw):
    return dict(type="close", portrait=pt(p), **kw)


def insert(img, **kw):
    return dict(type="insert", image=img, **kw)


S = {}
# ---------------- Scene 1 - cold open ----------------
S["1.1"] = stage("rooftop_night", cam=cam(6, -150, 150, 1.0, 1.02), ambient=["lights", "wind"], clouds=True, grade=NIGHT, fx=["fade_in"])
S["1.2"] = stage("rooftop_night", [ch(sp("akari_stand_side_sad"), 1200, 1010, 640, sway=1.4)], cam=cam(6.5, 0, 40, 1.0, 1.08, dolly=.05),
                 ambient=["wind"], clouds=True, grade=NIGHT, char_grade=NIGHT_CH)
S["1.3"] = close("akari_cu_sad", cam=cam(6.5, 0, 0, 1.0, 1.06), ambient=["dust"], grade=NIGHT)
S["1.4"] = insert(pr("akari_hairpin_insert"), crop=[.4, 0, .8, .4], glow=True, ambient=["dust"], grade=NIGHT)
S["1.5"] = close("akari_cu_scared", cam=cam(5.5, 0, 0, 1.0, 1.05, 30, -20), ambient=["dust"], grade=NIGHT, fx=["shake:3.5:4.5:6"])
S["1.6"] = stage("rooftop_night", [
    ch(sp("lantern_float"), 1350, 1100, 820, sway=1.6, breathe=2, glow=(120, 190, 255), shadow=False,
       path=[[0, 1350, 1500, 820], [2.5, 1350, 1060, 820], [6.5, 1350, 1040, 820]]),
    ch(sp("akari_stand_side_sad"), 520, 1020, 600, flip=False)],
    cam=cam(6.5, 0, 60, 1.0, 1.1), ambient=["talismans", "wind"], grade=NIGHT, char_grade=NIGHT_CH, fx=["flash_in", "shake:0:1:10"])
S["1.7"] = dict(type="title", bg=bg("moon_sky"), text="HOSHINO", sub="Episode 1: The City That Forgets", ambient=["talismans"])
# ---------------- Scene 2 - morning ----------------
S["2.1"] = dict(type="title", bg=bg("street_sakura_morning"), text="", sub="One day earlier", ambient=["petals"])
S["2.2"] = stage("street_sakura_morning", [ch(RUN, 960, 1010, 560, screen=True, cycle_fps=12, sway=1.6)], overscan=1.7, parallax=14,
                 cam=[[0, -650, 0, 1.0, 0], [5, 650, 0, 1.0, 0]], bg_blur=9, ambient=["petals"], fx=["speedlines"], grade=DAY)
S["2.3"] = stage("street_sakura_morning", [ch(RUN, 900, 1250, 820, screen=True, cycle_fps=12, sway=1.6)], overscan=1.7, parallax=14,
                 cam=[[0, -650, -40, 1.05, 0], [6, 650, -40, 1.05, 0]], bg_blur=15, ambient=["petals"], fx=["speedlines"], grade=DAY)
S["2.4"] = insert(bg("street_sakura_morning"), crop=[.05, .05, .55, .55], ambient=["petals"], grade=DAY)
SIL = lambda x, h=430: ch(sp("akari_sit_chair"), x, 1080, h, silhouette=.55, shadow=False, sway=0, breathe=0)
S["2.5"] = stage("classroom_day", [SIL(300), SIL(1650), ch(sp("akari_stand_front_tired"), 960, 1060, 700, sway=1.2, breathe=3)],
                 cam=cam(4.5, 0, 0, 1.0, 1.12, dolly=.06), grade=DAY, ambient=["dust"])
S["2.6"] = stage("classroom_day", [ch(sp("mio_sit_chair"), 1300, 1080, 640, flip=True), ch(sp("akari_sit_chair"), 650, 1080, 640)],
                 cam=cam(7.5, 0, 0, 1.0, 1.06), grade=DAY, ambient=["dust"])
S["2.7"] = close("mio_cu_teasing", cam=cam(5, 0, 0, 1.0, 1.04), grade=DAY)
S["2.8"] = close("akari_cu_happy", cam=cam(4.5, -30, 30, 1.03, 1.03), grade=DAY, ambient=["petals"])
S["2.9"] = insert(pr("photo_akari_yui"), phone=bg("classroom_day"), grade=DAY)
S["2.10"] = close("akari_cu_sad", cam=cam(6.5, 0, 0, 1.0, 1.05), grade={"vignette": .45, "sat": .9}, ambient=["dust"])
S["2.11"] = stage("classroom_day", [ch(sp("mio_sit_chair"), 1250, 1080, 640, flip=True), ch(sp("akari_sit_chair"), 650, 1080, 640)],
                  cam=cam(5.5, 0, 0, 1.06, 1.06), grade=DAY, ambient=["dust"])
S["2.12"] = stage("classroom_day", cam=cam(3, -120, 120, 1.0, 1.0), grade=DAY, ambient=["petals"])
# ---------------- Scene 3 - Ren ----------------
S["3.1"] = stage("rooftop_day", [ch(sp("akari_sit_floor"), 1100, 1000, 480, sway=1.2)], cam=cam(4.5, -120, 60), clouds=True, ambient=["wind"], grade=DAY)
S["3.2"] = stage("rooftop_day", [ch(sp("akari_sit_floor"), 1300, 1020, 520),
                                 ch(WALK, 0, 1040, 760, cycle_fps=12, path=[[0, 150, 1040, 760], [5, 900, 1040, 760]])],
                 cam=cam(5, -80, 80), clouds=True, grade=DAY)
S["3.3"] = close("akari_cu_surprised", cam=cam(5, 0, 0, 1.0, 1.04), grade=DAY)
S["3.4"] = stage("rooftop_day", [ch(sp("ren_sit_floor_give"), 760, 1040, 560), ch(sp("akari_sit_floor"), 1250, 1040, 540, flip=True)],
                 cam=cam(6, 60, -60), clouds=True, grade=DAY)
S["3.5"] = close("akari_cu_embarrassed", cam=[[0, 0, 0, 1.0, 0], [.4, 0, -12, 1.03, 0], [5, 0, 0, 1.02, 0]], grade=DAY)
S["3.6"] = stage("rooftop_day", [ch(sp("ren_sit_floor_give"), 820, 1000, 470), ch(sp("akari_sit_floor"), 1180, 1000, 460, flip=True)],
                 cam=cam(4, 0, 0, 1.0, 1.06), clouds=True, ambient=["wind"], grade=DAY)
S["3.7"] = close("ren_cu_tired", cam=cam(6.5, 0, 0, 1.0, 1.05), grade=DAY)
S["3.8"] = close("ren_cu_tired", cam=cam(6, -30, 30, 1.05, 1.05), grade=DAY, seed=4)
S["3.9"] = close("akari_cu_shocked", cam=[[0, 0, 0, 1.0, 0], [.25, 0, 0, 1.35, 0], [3, 0, 0, 1.38, 0]], grade=DAY, fx=["flash_in"])
S["3.10"] = close("akari_cu_shocked", cam=cam(5.5, 0, 0, 1.04, 1.06), grade=DAY, fx=["shake:0:5.5:5"])
S["3.11"] = close("ren_cu_confused", cam=cam(5.5, 0, 0, 1.0, 1.05), grade=DAY)
S["3.12"] = stage("rooftop_day", [ch(sp("akari_sit_floor"), 1350, 1010, 500, sway=.6),
                                  ch(WALK, 0, 1030, 700, cycle_fps=12, flip=True, path=[[0, 900, 1030, 700], [4, 250, 1000, 640]])],
                  cam=cam(4, 0, 0, 1.08, 1.0), clouds=True, grade=DAY)
# ---------------- Scene 4 - the vanishing ----------------
S["4.1"] = stage("classroom_day", [SIL(260), SIL(700, 400), SIL(1500)], cam=cam(4, -120, 120), grade=WARM, char_grade=WARM_CH, ambient=["dust"])
S["4.2"] = stage("classroom_day", [ch(sp("akari_sit_chair"), 900, 1080, 700, flip=True)], cam=cam(6, 0, 0, 1.0, 1.07), grade=WARM, char_grade=WARM_CH, ambient=["dust"])
S["4.3"] = stage("classroom_day", [SIL(300), ch(sp("ren_stand_book"), 1100, 1080, 720, breathe=2)], cam=cam(5.5, -100, 60), grade=WARM, char_grade=WARM_CH)
S["4.4"] = stage("classroom_day", [ch(sp("ren_stand_book"), 960, 1100, 760, breathe=2)], cam=cam(6.5, 0, 0, 1.04, 1.04), grade=WARM, char_grade=WARM_CH, ambient=["dust"])
S["4.5"] = close("ren_cu_tired", cam=cam(3, 0, 0, 1.04, 1.04), grade=WARM, fx=["glitch:0.4:3", "white_out"])
S["4.6"] = stage("classroom_day", cam=cam(2.5, 0, 0, 1.04, 1.04), grade=WARM, ambient=["fireflies"], fx=["flash_in"])
S["4.7"] = stage("classroom_day", cam=cam(3.5, 0, 0, 1.0, 1.08, dolly=.06), grade=WARM)
S["4.8"] = close("akari_cu_shocked", cam=cam(4.5, 0, 40, 1.03, 1.03, 0, -40), grade=WARM, fx=["shake:0:.6:8"])
S["4.9"] = stage("classroom_day", [SIL(250), SIL(1650), SIL(1250, 380), ch(sp("akari_reach_front_shocked"), 900, 1080, 760, breathe=3)],
                 cam=cam(5, 0, 0, 1.0, 1.0), grade=WARM, char_grade=WARM_CH)
S["4.10"] = insert(bg("classroom_day"), crop=[.25, .1, .75, .55], chalk={"title": "Duty roster", "names": [["Tachibana", None], ["Kurosaki", 1.2], ["Hoshino", None]]},
                   cam=[[0, -40, 0, 1.0, 0], [4, 40, 0, 1.0, 0]], grade=WARM)
S["4.11"] = stage("classroom_day", [ch(sp("mio_sit_chair"), 1250, 1080, 680, flip=True), ch(sp("akari_reach_front_shocked"), 620, 1080, 760)],
                  cam=cam(7, 0, 0, 1.0, 1.06), grade=WARM, char_grade=WARM_CH)
S["4.12"] = close("mio_cu_worried", cam=cam(5, 0, 0, 1.0, 1.04), grade=WARM)
S["4.13"] = close("akari_cu_scared", cam=cam(5.5, 0, 0, 1.0, 1.06), grade=WARM, fx=["desat_ramp"])
S["4.14"] = insert(pr("akari_hairpin_insert"), crop=[.4, 0, .8, .4], glow=True, cam=[[0, 0, 0, 1.0, 0], [3, 0, 0, 1.2, 0]], ambient=["fireflies"], fx=["flash_in"])
S["4.15"] = close("akari_cu_determined", cam=cam(5, 0, 0, 1.05, 1.2), grade=WARM)
# ---------------- Scene 5 - search ----------------
S["5.1"] = stage("city_dusk_street", [ch(RUN, 960, 1010, 560, screen=True, cycle_fps=12, sway=1.6)], overscan=1.7, parallax=14,
                 cam=[[0, -650, 0, 1.0, 0], [4.5, 650, 0, 1.0, 0]], bg_blur=9, fx=["speedlines"], grade=DUSK, char_grade=DUSK_CH)
S["5.2"] = stage("city_dusk_street", [ch(RUN, 900, 1250, 820, screen=True, cycle_fps=12, sway=1.6), SIL(1500, 600), SIL(300, 560)], overscan=1.7, parallax=14,
                 cam=[[0, -650, -40, 1.05, 0], [6, 650, -40, 1.05, 0]], bg_blur=15, ambient=["lights"], fx=["speedlines"], grade=DUSK, char_grade=DUSK_CH)
S["5.3"] = insert(bg("city_dusk_street"), crop=[.3, .15, .75, .6], blur_region=[.3, .2, .7, .7], cam=[[0, -60, 0, 1.0, 0], [4, 60, 0, 1.0, 0]], grade=DUSK)
S["5.4"] = stage("city_dusk_street", [ch(sp("akari_stand_side_sad"), 960, 1040, 620)], cam=cam(5.5, 0, 0, 1.1, 1.0), grade=DUSK, char_grade=DUSK_CH, fx=["desat_ramp"])
S["5.5"] = close("akari_cu_scared", cam=cam(4, 0, 0, 1.0, 1.05), grade={"sat": .45, "vignette": .5})
S["5.6"] = stage("apartment_hall_dusk", [ch(sp("akari_stand_side_sad"), 1100, 1040, 600)], cam=cam(4, 0, 0, 1.0, 1.1, dolly=.08), grade=DUSK, char_grade=DUSK_CH,
                 fx=["glitch:1.2:1.3"])
S["5.7"] = insert(bg("apartment_hall_dusk"), crop=[.35, .25, .65, .65], cam=[[0, 0, 0, 1.0, 0], [5, 0, 0, 1.15, 0]], grade=DUSK)
S["5.8"] = close("akari_cu_tearful", cam=cam(5, 0, 0, 1.03, 1.03), grade=DUSK, fx=["shake:1.0:1.2:5", "shake:1.6:1.8:5", "shake:2.2:2.4:5"])
S["5.9"] = insert(pr("akari_hairpin_insert"), crop=[.4, 0, .8, .4], glow=True, cam=[[0, 0, 0, 1.2, 0], [3, 0, 0, 1.0, 0]], ambient=["fireflies"], fx=["white_out"])
S["5.10"] = insert(bg("moon_sky"), cam=[[0, 0, -120, 1.15, 0], [4.5, 0, 80, 1.15, 0]], fx=["goldthread"], ambient=["lights"])
S["5.11"] = stage("rooftop_night", [ch(sp("akari_stand_side_determined"), 0, 1020, 640, path=[[0, 300, 1020, 640], [2.5, 900, 1020, 640], [5.5, 900, 1020, 640]])],
                  cam=cam(5.5, 0, 0, 1.0, 1.08), clouds=True, ambient=["wind"], grade=NIGHT, char_grade=NIGHT_CH)
S["5.12"] = dict(type="reuse", clip=os.path.join(DET, "akari-backflip-detailed.mp4"), clip_in=0.0, clip_out=5.17)
S["5.13"] = dict(type="reuse", clip=os.path.join(DET, "akari-backflip-detailed.mp4"), clip_in=5.17, clip_out=9.08)
# ---------------- Scene 6 - Lantern ----------------
LAN = lambda x, y, h, **kw: ch(sp("lantern_float"), x, y, h, sway=1.6, breathe=2, glow=(120, 190, 255), shadow=False, **kw)
S["6.1"] = insert(pr("akari_hairpin_insert"), crop=[.4, 0, .8, .4], glow=True, cam=[[0, 0, 0, 1.0, 0], [3, 0, 0, 1.15, 0]], ambient=["talismans"])
S["6.2"] = stage("rooftop_night", [LAN(1350, 1060, 820, path=[[0, 1350, 1500, 820], [2.5, 1350, 1060, 820], [9, 1350, 1040, 820]]),
                                   ch(sp("akari_stand_side_sad"), 560, 1020, 600)],
                 cam=cam(5.5, 0, 0, 1.0, 1.08), ambient=["talismans", "wind"], grade=NIGHT, char_grade=NIGHT_CH, fx=["flash_in"])
S["6.3"] = close("akari_cu_shocked", cam=cam(5, 0, 0, 1.03, 1.05), grade=NIGHT, fx=["shake:0:5:4"])
S["6.4"] = stage("rooftop_night", [LAN(960, 1120, 980)], cam=cam(7.5, 0, 0, 1.0, 1.08), ambient=["talismans"], grade=NIGHT)
S["6.5"] = stage("rooftop_night", [ch(sp("yui_stand_side"), 1000, 1030, 640, sway=1.6, glow=(255, 210, 120))], cam=cam(7.5, 120, -120),
                 ambient=["talismans", "wind"], grade={"sat": .35, "bright": .85, "vignette": .8}, char_grade={"sat": .5})
S["6.6"] = close("akari_cu_tearful", cam=cam(4.5, 0, 0, 1.0, 1.05), grade=NIGHT, ambient=["talismans"])
S["6.7"] = stage("rooftop_night", [LAN(1300, 1080, 860, path=[[0, 1400, 1080, 860], [6, 1250, 1080, 860]]), ch(sp("akari_stand_side_sad"), 640, 1020, 620)],
                 cam=cam(5.5, -60, 60), ambient=["talismans"], grade=NIGHT, char_grade=NIGHT_CH)
S["6.8"] = insert(bg("moon_sky"), cam=[[0, 0, 0, 1.0, 0], [6, 0, 0, 1.25, 0]], grade={"bright": .9, "vignette": .7}, ambient=["lights"])
S["6.9"] = stage("rooftop_night", [ch(sp("akari_stand_side_determined"), 0, 1020, 620, path=[[0, 520, 1020, 620], [3, 700, 1020, 620]]),
                                   LAN(1300, 1080, 860)],
                 cam=cam(7, 0, 0, 1.1, 1.0), ambient=["talismans"], grade=NIGHT, char_grade=NIGHT_CH)
# ---------------- Scene 7 - cliffhanger ----------------
S["7.1"] = close("akari_cu_determined", cam=cam(4.5, 0, 0, 1.0, 1.06), grade=NIGHT, ambient=["fireflies"])
S["7.2"] = stage("rooftop_night", [ch(sp("akari_grip_side"), 960, 1000, 560, sway=1.6)], cam=[[0, 0, 60, 1.12, 0], [3.5, 0, -60, 1.0, 0]],
                 clouds=True, ambient=["wind"], grade=NIGHT, char_grade=NIGHT_CH)
S["7.3"] = stage("mio_room_night", [ch(sp("mio_sit_bed"), 960, 1080, 680, sway=.3)], cam=cam(3.5, 0, 0, 1.0, 1.06),
                 grade={"bright": .75, "tint": [1.0, .92, .85], "vignette": .6}, char_grade={"bright": .8, "tint": [1.02, .94, .88]})
S["7.4"] = insert(pr("photo_mio_akari"), blur_region=[.5, 0, 1.0, .8], cam=[[0, 0, 0, 1.0, 0], [3, 0, 0, 1.1, 0]], grade={"bright": .8, "vignette": .6})
S["7.5"] = close("mio_cu_confused", cam=cam(4, 0, 0, 1.0, 1.04), grade={"bright": .8, "vignette": .6}, fx=["fade_out"])
S["7.6"] = dict(type="title", bg=bg("moon_sky"), text="", sub="Next week: Episode 2", ambient=["lights"], fx=["fade_in"])


def script_shots():
    txt = open(os.path.join(HERE, "02-script.md")).read().split("## Appendix")[0]
    out = []
    for block in re.split(r"\n(?=### )", txt):
        m = re.match(r"### (\d+\.\d+) \| ([\d.]+)s \|", block)
        if not m:
            continue
        sfx = [l[4:].strip() for l in block.splitlines() if l.startswith("SFX:")]
        mus = [l[6:].strip() for l in block.splitlines() if l.startswith("Music:")]
        out.append((m.group(1), float(m.group(2)), sfx, mus))
    return out


def main():
    os.makedirs(os.path.join(WK, "shots"), exist_ok=True)
    timeline, t = [], 0.0
    for sid, secs, sfx, mus in script_shots():
        R = dict(S[sid])
        lines = [v for v in VOICE if v["shot"] == sid and not v.get("reuse")]
        place, cur = [], 0.35
        for v in sorted(lines, key=lambda v: v["k"]):
            place.append({"t": cur, "file": os.path.join(WK, "voice", v["file"]), "speaker": v["speaker"], "vo": v["vo"]})
            cur += v["seconds"] + 0.3
        need = cur - 0.3 + 0.6 if lines else 0
        if R["type"] == "reuse":
            dur = R["clip_out"] - R["clip_in"]
        else:
            dur = round(max(secs, need), 2)
        R["dur"] = dur
        R.setdefault("seed", abs(hash(sid)) % 997)
        if R["type"] == "close":
            spk = R["portrait"].split("/")[-1].split("_")[0].upper()
            R["voice"] = [[p["t"], p["file"]] for p in place if p["speaker"] == spk and not p["vo"]]
        if R["type"] == "stage":
            for c in R.get("chars", []):
                if c.get("glow") == (120, 190, 255) or (c.get("glow") and "lantern" in c["frames"][0]):
                    c["pulse_wav"] = [[p["t"], p["file"]] for p in place if p["speaker"] == "LANTERN"]
        json.dump(R, open(os.path.join(WK, "shots", f"{sid}.json"), "w"), indent=1)
        timeline.append({"shot": sid, "start": round(t, 3), "dur": dur, "type": R["type"], "voice": place, "sfx": sfx, "music": mus})
        t += dur
    json.dump(timeline, open(os.path.join(WK, "timeline.json"), "w"), indent=1)
    print(f"{len(timeline)} shots, {t:.1f} s ({t / 60:.2f} min)")


if __name__ == "__main__":
    main()
