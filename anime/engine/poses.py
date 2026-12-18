"""Backflip key poses as OpenPose skeletons (COCO-18), side view facing right.

Each pose is drawn upright in the body's own frame; the rotation of the flip is
added later by the compositor, so the image model never has to draw her upside
down (the thing every model failed at). Coordinates on a 1024x1024 canvas,
same scale for every pose so the cut-outs line up.
"""
import math
from PIL import Image, ImageDraw

# 0 nose 1 neck 2 Rsho 3 Relb 4 Rwri 5 Lsho 6 Lelb 7 Lwri 8 Rhip 9 Rkne 10 Rank
# 11 Lhip 12 Lkne 13 Lank 14 Reye 15 Leye 16 Rear 17 Lear  (None = hidden)
LIMBS = [(1, 2), (1, 5), (2, 3), (3, 4), (5, 6), (6, 7), (1, 8), (8, 9), (9, 10),
         (1, 11), (11, 12), (12, 13), (1, 0), (0, 14), (14, 16), (0, 15), (15, 17)]
COLORS = [(255, 0, 0), (255, 85, 0), (255, 170, 0), (255, 255, 0), (170, 255, 0), (85, 255, 0),
          (0, 255, 0), (0, 255, 85), (0, 255, 170), (0, 255, 255), (0, 170, 255), (0, 85, 255),
          (0, 0, 255), (85, 0, 255), (170, 0, 255), (255, 0, 255), (255, 0, 170), (255, 0, 85)]


def _pose(nose, neck, rs, re, rw, ls, le, lw, rh, rk, ra, lh, lk, la, reye, rear, leye=None, lear=None):
    return [nose, neck, rs, re, rw, ls, le, lw, rh, rk, ra, lh, lk, la, reye, leye, rear, lear]


POSES = {
    # A - ready stance, slightly 3/4 so the model reads the body clearly
    "a_ready": _pose((560, 215), (515, 262), (490, 285), (478, 405), (492, 515), (545, 282), (560, 400), (575, 505),
                     (492, 530), (500, 700), (490, 870), (535, 530), (548, 700), (560, 870),
                     (550, 195), (505, 200), (572, 197)),
    # B - deep crouch, arms swung back (anticipation)
    "b_crouch": _pose((640, 405), (585, 440), (565, 460), (480, 515), (400, 485), (600, 455), (505, 505), (425, 470),
                      (450, 630), (585, 725), (505, 875), (475, 630), (610, 720), (530, 875),
                      (628, 385), (575, 390)),
    # C - take-off: fully stretched, arms overhead, head back, on her toes
    "c_takeoff": _pose((540, 248), (505, 300), (490, 322), (470, 205), (455, 95), (522, 318), (500, 198), (485, 88),
                       (482, 560), (488, 730), (470, 905), (502, 560), (510, 730), (495, 900),
                       (528, 230), (478, 248)),
    # D - tuck: knees to chest, hands on shins, chin in
    "d_tuck": _pose((548, 405), (490, 385), (478, 405), (535, 515), (592, 500), (505, 400), (560, 510), (612, 495),
                    (452, 585), (600, 455), (565, 620), (470, 585), (620, 450), (585, 615),
                    (538, 382), (482, 375)),
    # E - opening out: legs reaching down for the floor, arms forward for balance
    "e_open": _pose((545, 262), (505, 305), (490, 325), (560, 255), (625, 190), (522, 320), (580, 250), (642, 185),
                    (485, 560), (540, 715), (515, 880), (505, 560), (560, 712), (535, 878),
                    (535, 242), (485, 248)),
    # F - three-point landing: right hand on the floor, left arm back, left knee low
    "f_land": _pose((650, 505), (592, 525), (578, 545), (612, 690), (622, 830), (610, 540), (510, 575), (420, 548),
                    (455, 700), (610, 745), (565, 885), (478, 700), (430, 860), (285, 885),
                    (640, 482), (586, 486)),
}

# expression / extra wording per pose (Animagine tag style)
EXTRA = {
    "a_ready": "standing, serious, looking ahead, closed mouth",
    "b_crouch": "crouching, knees bent, arms behind back, determined, leaning forward",
    "c_takeoff": "jumping, arms up, outstretched arms, stretching, open mouth, motion lines",
    "d_tuck": "midair, curled up, hugging own legs, knees to chest, eyes closed, hair flowing, motion lines",
    "e_open": "midair, outstretched arms, legs together, hair flowing, wind, looking down",
    "f_land": "superhero landing, one knee down, hand on ground, smirk, looking ahead, hair flowing",
}


# ---- v2: 10 poses, a TV-anime-like count for a backflip --------------------------------
POSES10 = {
    "p01_ready": POSES["a_ready"],
    # deep squat, torso forward over the knees, arms swung back, both feet flat
    "p02_crouch": _pose((705, 480), (654, 506), (640, 525), (545, 575), (455, 560), (665, 520), (570, 570), (480, 552),
                        (460, 690), (620, 738), (555, 895), (482, 690), (640, 732), (578, 893),
                        (695, 460), (648, 462)),
    "p03_takeoff": POSES["c_takeoff"],
    # legs driving up out of the crouch, arms swinging forward and up (between crouch and take-off)
    "p03b_push": _pose((650, 360), (600, 400), (588, 420), (640, 340), (690, 260), (612, 416), (660, 345), (710, 265),
                       (470, 640), (555, 760), (530, 905), (490, 640), (575, 755), (552, 903),
                       (640, 340), (595, 345)),
    # layout: body stretched and arched, arms reaching up and back, head back, legs trailing
    "p04_arch": _pose((525, 235), (505, 300), (495, 322), (440, 215), (390, 120), (520, 318), (460, 210), (410, 112),
                      (530, 560), (515, 725), (470, 880), (548, 560), (535, 722), (490, 878),
                      (510, 225), (470, 255)),
    # knees coming up, hands reaching for the shins
    "p05_tuck_in": _pose((545, 330), (490, 340), (480, 360), (560, 450), (630, 500), (505, 355), (578, 445), (648, 495),
                         (470, 590), (640, 560), (610, 730), (488, 590), (658, 556), (628, 726),
                         (535, 312), (488, 318)),
    "p06_tuck": POSES["d_tuck"],
    # legs kicking out of the tuck, arms opening forward
    "p07_untuck": _pose((550, 300), (500, 320), (490, 340), (590, 330), (680, 310), (512, 335), (605, 325), (695, 305),
                        (470, 575), (590, 690), (570, 860), (490, 575), (610, 685), (590, 856),
                        (540, 282), (495, 290)),
    "p08_open": POSES["e_open"],
    "p09_land": POSES["f_land"],
    # standing up out of the landing, confident, left hand on hip
    "p10_recover": _pose((560, 215), (515, 262), (490, 285), (478, 405), (492, 515), (545, 282), (600, 400), (548, 500),
                         (492, 530), (500, 700), (490, 870), (535, 530), (548, 700), (560, 870),
                         (550, 195), (505, 200), (572, 197)),
}
EXTRA10 = {   # keep short: pose words go first and the whole prompt must fit CLIP's 77 tokens
    "p01_ready": "standing, serious",
    "p02_crouch": "squatting, crouching low, leaning forward, arms behind back",
    "p03_takeoff": "jumping, arms up, reaching up",
    "p03b_push": "jumping, standing up from squat, arms swinging up",
    "p04_arch": "midair, arched back, arms up, looking up",
    "p05_tuck_in": "midair, knees up, reaching for knees",
    "p06_tuck": "midair, curled up, hugging own legs, knees to chest",
    "p07_untuck": "midair, legs extending, arms forward",
    "p08_open": "midair, legs together, arms forward, looking down",
    "p09_land": "superhero landing, one knee down, hand on ground",
    "p10_recover": "standing, hand on hip, confident smile",
}


def draw(pose, size=1024, stick=12, dot=8):
    img = Image.new("RGB", (size, size), (0, 0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    s = size / 1024
    for i, (a, b) in enumerate(LIMBS):
        pa, pb = pose[a], pose[b]
        if pa is None or pb is None:
            continue
        (x1, y1), (x2, y2) = [(p[0] * s, p[1] * s) for p in (pa, pb)]
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        length = math.hypot(x2 - x1, y2 - y1)
        ang = math.atan2(y2 - y1, x2 - x1)
        pts = []
        for t in range(0, 360, 15):
            u = math.radians(t)
            ex, ey = length / 2 * math.cos(u), stick * s * math.sin(u)
            pts.append((mx + ex * math.cos(ang) - ey * math.sin(ang), my + ex * math.sin(ang) + ey * math.cos(ang)))
        c = COLORS[i]
        d.polygon(pts, fill=(int(c[0] * .6), int(c[1] * .6), int(c[2] * .6), 255))
    for i, p in enumerate(pose):
        if p is None:
            continue
        x, y = p[0] * s, p[1] * s
        d.ellipse((x - dot * s, y - dot * s, x + dot * s, y + dot * s), fill=COLORS[i])
    return img


if __name__ == "__main__":
    import sys
    out = sys.argv[1] if len(sys.argv) > 1 else "poses.png"
    tiles = [draw(p, 512) for p in POSES10.values()]
    sheet = Image.new("RGB", (512 * 5, 512 * 2))
    for i, t in enumerate(tiles):
        sheet.paste(t, (512 * (i % 5), 512 * (i // 5)))
    sheet.save(out)
    print("saved", out)
