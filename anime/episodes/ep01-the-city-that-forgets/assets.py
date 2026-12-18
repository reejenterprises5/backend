"""Episode 1 drawing list -> Kaggle manifests (anime/kaggle/build_job.py).

  python3 assets.py batch1   # backgrounds (+depth) and Akari
  python3 assets.py batch2   # Mio, Ren, Yui, Lantern (needs refs picked from the cast designs)
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "engine"))
from poses import POSES10, _pose, gait  # noqa: E402

A = "/home/user/backend/anime"
TAGS = {
    "akari": "1girl, solo, silver hair, long hair, red streak, amber eyes, star hair ornament, black jacket, serafuku, "
             "red neckerchief, black pleated skirt, bike shorts, sneakers",
    "mio": "1girl, solo, short hair, brown hair, bob cut, green eyes, round glasses, beige cardigan, serafuku, red neckerchief, navy pleated skirt",
    "ren": "1boy, solo, messy hair, black hair, grey eyes, tired eyes, navy blazer, white shirt, loose necktie, dark trousers",
    "yui": "1girl, solo, long hair, silver hair, amber eyes, star hair ornament, white blouse, beige cardigan, long skirt",
    "lantern": "no humans, faceless tall spirit, made of pale blue light, glowing body, floating paper talismans, ofuda, robe of light, ethereal",
}

CU_TAGS = {   # close-ups: drop the clothes/shoes below the frame to stay inside 77 tokens
    "akari": "1girl, solo, silver hair, long hair, red streak, amber eyes, star hair ornament, black jacket, serafuku, red neckerchief",
    "mio": "1girl, solo, short hair, brown hair, bob cut, green eyes, round glasses, beige cardigan, serafuku",
    "ren": "1boy, solo, messy hair, black hair, grey eyes, navy blazer, white shirt, loose necktie",
    "yui": "silver hair, long hair, amber eyes, star hair ornament",
}
# ---- skeletons -------------------------------------------------------------------------------------------
STAND_SIDE = POSES10["p01_ready"]
STAND_FRONT = _pose((512, 215), (512, 280), (440, 292), (420, 410), (410, 520), (584, 292), (604, 410), (614, 520),
                    (472, 540), (466, 710), (460, 880), (552, 540), (558, 710), (564, 880), (492, 198), (468, 210), (532, 198), (556, 210))
REACH_FRONT = _pose((512, 215), (512, 280), (440, 292), (360, 330), (270, 315), (584, 292), (604, 410), (614, 520),
                    (472, 540), (466, 710), (460, 880), (552, 540), (558, 710), (564, 880), (492, 198), (468, 210), (532, 198), (556, 210))
BOOK_FRONT = _pose((512, 215), (512, 280), (440, 292), (452, 400), (488, 352), (584, 292), (572, 400), (536, 352),
                   (472, 540), (466, 710), (460, 880), (552, 540), (558, 710), (564, 880), (492, 198), (468, 210), (532, 198), (556, 210))
SIT_CHAIR = _pose((520, 320), (470, 360), (462, 380), (500, 490), (580, 500), (482, 375), (520, 485), (600, 495),
                  (470, 600), (640, 600), (630, 780), (490, 600), (660, 596), (650, 776), (510, 300), (465, 305))
SIT_FLOOR = _pose((480, 480), (430, 520), (425, 540), (480, 620), (530, 560), (445, 535), (500, 615), (550, 555),
                  (440, 760), (560, 620), (610, 770), (460, 760), (580, 615), (630, 766), (470, 460), (425, 465))
SIT_FLOOR_GIVE = _pose((480, 480), (430, 520), (425, 540), (530, 590), (640, 560), (445, 535), (500, 615), (550, 600),
                       (440, 760), (560, 620), (610, 770), (460, 760), (580, 615), (630, 766), (470, 460), (425, 465))
GRIP_SIDE = _pose((560, 215), (515, 262), (490, 285), (500, 400), (560, 345), (545, 282), (560, 400), (575, 505),
                  (492, 530), (500, 700), (490, 870), (535, 530), (548, 700), (560, 870), (550, 195), (505, 200), (572, 197))
SIT_BED = _pose((520, 320), (470, 360), (462, 380), (500, 480), (560, 520), (482, 375), (520, 478), (575, 515),
                (470, 600), (640, 610), (640, 800), (490, 600), (660, 606), (660, 796), (510, 300), (465, 305))


def walk_pockets(i, n=6):
    p = gait(i / n, "walk")
    # hands in pockets: wrists/elbows by the hips
    p[3] = (p[2][0] + 6, p[2][1] + 118); p[4] = (p[8][0] + 22, p[8][1] - 6)
    p[6] = (p[5][0] + 6, p[5][1] + 118); p[7] = (p[11][0] + 22, p[11][1] - 6)
    return p


S2 = [11, 22]
Q_BG = ""


def batch1():
    bgs = [
        {"id": "rooftop_night", "image": f"{A}/samples/akari-detailed/bg_rooftop.png"},
        {"id": "moon_sky", "image": f"{A}/samples/akari-detailed/bg_moon.png"},
        {"id": "street_sakura_morning", "prompt": "residential shopping street, morning, cherry blossoms, cherry trees in full bloom, small shops, "
                                                   "blank shop sign, soft sunlight, pastel colors, wide shot, from side", "seeds": [7, 8]},
        {"id": "classroom_day", "prompt": "classroom, school desk, rows of desks, chair, large windows, curtains, blackboard, sunlight, "
                                          "wide shot, empty classroom", "seeds": [7, 8]},
        {"id": "rooftop_day", "prompt": "school rooftop, day, chain-link fence, concrete floor, blue sky, white clouds, cityscape, "
                                        "stairwell door, wide shot, from side", "seeds": [7, 8]},
        {"id": "city_dusk_street", "prompt": "city street, dusk, crosswalk, posters on wall, shop signs, streetlights, orange sky, purple sky, "
                                             "wide shot, from side", "seeds": [7, 8]},
        {"id": "apartment_hall_dusk", "prompt": "apartment building, outdoor corridor, row of metal doors, nameplates, fluorescent light, railing, "
                                                "dusk, city view, perspective", "seeds": [7, 8]},
        {"id": "mio_room_night", "prompt": "bedroom, night, desk lamp, bookshelf, window, curtains, moonlight, bed, tidy room, indoors", "seeds": [7, 8]},
    ]
    poses = []
    for ex in ("sad", "determined"):
        poses.append({"id": f"akari_stand_side_{ex}", "char": "akari", "skeleton": STAND_SIDE, "words": f"standing, {ex}, hair blowing in wind", "seeds": S2})
    for i in range(6):
        poses.append({"id": f"akari_run{i + 1:02d}", "char": "akari", "skeleton": gait(i / 6, "run"), "words": "running, determined, school bag", "seeds": S2})
    poses += [
        {"id": "akari_stand_front_tired", "char": "akari", "skeleton": STAND_FRONT, "words": "standing, tired, panting, sweat", "view": "full body, from front", "seeds": S2},
        {"id": "akari_reach_front_shocked", "char": "akari", "skeleton": REACH_FRONT, "words": "standing, shocked, reaching out, outstretched arm", "view": "full body, from front", "seeds": S2},
        {"id": "akari_sit_chair", "char": "akari", "skeleton": SIT_CHAIR, "words": "sitting, chair, desk, looking to the side", "seeds": S2},
        {"id": "akari_sit_floor", "char": "akari", "skeleton": SIT_FLOOR, "words": "sitting, knees up, eating bread", "seeds": S2},
        {"id": "akari_grip_side", "char": "akari", "skeleton": GRIP_SIDE, "words": "standing, hand on own chest, determined", "seeds": S2},
    ]
    portraits = [{"id": f"akari_cu_{e}", "char": "akari", "words": w, "seeds": S2, "bg": b} for e, w, b in (
        ("sad", "sad, looking down", "night, city lights, bokeh"),
        ("scared", "scared, wide eyes, sweat", "night, moonlight, dark"),
        ("happy", "happy, smile", "day, classroom, sunlight"),
        ("surprised", "surprised, wide eyes", "day, blue sky, rooftop"),
        ("embarrassed", "embarrassed, blush, pout", "day, blue sky, rooftop"),
        ("shocked", "shocked, wide eyes, tears", "day, classroom, sunlight"),
        ("determined", "determined, serious", "night, city lights, bokeh"),
        ("tearful", "tearful, tears, sad smile", "dusk, orange sky, city"))]
    portraits.append({"id": "akari_hairpin_insert", "char": "akari", "words": "hair ornament focus, glowing",
                      "seeds": S2, "talk": False, "bg": "night, sparkles"})
    return {"slug": "hoshino-ep01-batch1", "refs": {"akari": f"{A}/samples/akari-keyframes-v2/picked/p01_ready.png"},
            "tags": TAGS, "cu_tags": CU_TAGS, "backgrounds": bgs, "poses": poses, "portraits": portraits}


def batch2(refs):
    poses = [
        {"id": "mio_sit_chair", "char": "mio", "skeleton": SIT_CHAIR, "words": "sitting, chair, school desk, turning around, smile", "seeds": S2},
        {"id": "mio_sit_bed", "char": "mio", "skeleton": SIT_BED, "words": "sitting on bed, holding picture frame, blank expression", "seeds": S2},
        {"id": "ren_stand_book", "char": "ren", "skeleton": BOOK_FRONT, "words": "standing, holding book, reading, tired", "view": "full body, from front", "seeds": S2},
        {"id": "ren_sit_floor_give", "char": "ren", "skeleton": SIT_FLOOR_GIVE, "words": "sitting on floor, holding bread, offering food, gentle smile", "seeds": S2},
        {"id": "yui_stand_side", "char": "yui", "skeleton": STAND_SIDE, "words": "standing, determined, glowing hair ornament, hair blowing in wind", "seeds": S2},
        {"id": "lantern_float", "char": "lantern", "skeleton": None, "words": "floating, standing", "view": "full body, from front", "seeds": [11, 22, 33], "ip": 0.6},
    ]
    for i in range(6):
        poses.append({"id": f"ren_walk{i + 1:02d}", "char": "ren", "skeleton": walk_pockets(i), "words": "walking, hands in pockets", "seeds": S2})
    portraits = []
    for c, exprs in (("mio", ("teasing smile", "worried", "confused")), ("ren", ("tired", "confused", "gentle smile"))):
        for e in exprs:
            portraits.append({"id": f"{c}_cu_{e.split()[0]}", "char": c, "words": e, "seeds": S2,
                              "bg": "night, bedroom" if c == "mio" and e == "confused" else "day, classroom, sunlight"})
    portraits.append({"id": "photo_akari_yui", "char": "yui", "words": "2girls, selfie, smile, silver hair, star hair ornament, photo", "seeds": S2,
                      "talk": False, "bg": "day, park, cherry blossoms"})
    portraits.append({"id": "photo_mio_akari", "char": "mio", "words": "2girls, photo, laughing, brown hair, silver hair, friends", "seeds": S2,
                      "talk": False, "bg": "day, school, cherry blossoms"})
    return {"slug": "hoshino-ep01-batch2", "refs": refs, "tags": TAGS, "cu_tags": CU_TAGS, "poses": poses, "portraits": portraits}


if __name__ == "__main__":
    which = sys.argv[1]
    m = batch1() if which == "batch1" else batch2(json.loads(sys.argv[2]))
    out = os.path.join(HERE, "work", f"manifest_{which}.json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    json.dump(m, open(out, "w"), indent=1)
    from transformers import CLIPTokenizer
    t = CLIPTokenizer.from_pretrained("openai/clip-vit-large-patch14")
    Q = "anime screencap, masterpiece, high score, absurdres"
    worst = 0
    for p in m.get("poses", []):
        n = len(t(f"{p['words']}, {TAGS[p['char']]}, {p.get('view', 'full body, from side')}, white background, {Q}").input_ids)
        worst = max(worst, n)
        if n > 77:
            print("TOO LONG", p["id"], n)
    for p in m.get("portraits", []):
        n = len(t(f"{p['words']}, closed mouth, {CU_TAGS.get(p['char'], TAGS[p['char']])}, close-up, portrait, {p.get('bg', '')}, {Q}").input_ids)
        worst = max(worst, n)
        if n > 77:
            print("TOO LONG", p["id"], n)
    n_img = sum(len(b.get("seeds", [])) for b in m.get("backgrounds", [])) + sum(len(p["seeds"]) for p in m.get("poses", [])) \
        + sum(len(p["seeds"]) * (1 if not p.get("talk", True) else 3) for p in m.get("portraits", []))
    print(out, "images ~", n_img, "max tokens", worst)
