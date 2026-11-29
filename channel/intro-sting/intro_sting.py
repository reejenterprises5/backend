""""Behind the Walls" channel intro sting (used from Episode 3 on).

Reusable spec: returns scenes.json elements for the sting paragraph
(the line "Behind the Walls. Follow the spark."), times in seconds after the
paragraph's speech starts. Fits in ~3.9 s (ep03: 2.45 s voice + 1.5 s pause).

Beats: stickman walks in and scratches his head, a black "?" writes on above
him -> the "?" dot becomes the orange spark, he reaches up for it and the "?"
becomes a lightbulb with the spark inside -> the bulb flashes and
"Behind the Walls" writes on under him, tagline "Follow the spark." Hold.

Reuse in a new episode's scene generator:

    import sys; sys.path.insert(0, "/home/user/backend/channel/intro-sting")
    from intro_sting import sting
    scenes["p009"] = {"elements": sting()}          # or sting(speed=1.2) if the line is shorter

or copy the p009 entry of episodes/ep03-how-water-towers-keep-city-water-pressure/scenes.json
(identical output) - just check the sting paragraph is >= ~3.9 s long (voice + pause).
"""
import math

CX = 960          # centre column
QY = 190          # "?" centre (size 240): dot centre = (CX - 6, QY + 70)
FEET, H = 660, 290
TITLE_Y, TAG_Y = 750, 838


def _burst(cx, cy, r0, r1, n, at, until):
    out = []
    for i in range(n):
        a = i * 2 * math.pi / n + 0.2
        out.append({"type": "path", "points": [[round(cx + math.cos(a) * r0, 1), round(cy + math.sin(a) * r0, 1)],
                                               [round(cx + math.cos(a) * r1, 1), round(cy + math.sin(a) * r1, 1)]],
                    "color": "accent", "width": 8, "at": at, "until": until, "dur": 0.2})
    return out


def sting(speed=1.0, t0=0.0):
    """Element list. speed > 1 compresses the timing; t0 shifts it."""
    T = lambda v: round(t0 + v / speed, 2)
    dx, dy = CX - 6, QY + 70          # "?" dot -> spark / bulb centre
    man = lambda pose, a, u=None, **kw: dict({"type": "stickman", "x": CX, "y": FEET, "h": H, "pose": pose,
                                               "mood": "smile", "at": T(a)}, **({"until": T(u)} if u else {}), **kw)
    els = [
        # beat 1: walk in, scratch head, "?" writes on
        man("walk", 0, 0.7, **{"from": [CX - 520, FEET], "dur": 0.7 / speed}),
        man("think", 0.7, 1.55),
        {"type": "text", "text": "?", "x": CX, "y": QY, "size": 240, "color": "ink", "write": True,
         "at": T(0.55), "until": T(1.55), "dur": 0.45 / speed},
        # beat 2: the dot turns into the orange spark; he reaches up; "?" -> lightbulb
        {"type": "circle", "x": dx, "y": dy, "r": 12, "width": 24, "color": "accent", "at": T(1.0), "until": T(1.55),
         "dur": 0.15 / speed, "allow_overlap": True},
        {"type": "spark", "x": dx, "y": dy, "r": 34, "at": T(1.05), "dur": 0.3 / speed, "allow_overlap": True},
        man("wave", 1.55, mood="surprised"),
        {"type": "path", "points": [[dx - 40, dy + 52], [dx - 66, dy + 10], [dx - 70, dy - 34], [dx - 50, dy - 72],
                                    [dx, dy - 90], [dx + 50, dy - 72], [dx + 70, dy - 34], [dx + 66, dy + 10],
                                    [dx + 40, dy + 52]],
         "color": "ink", "width": 8, "at": T(1.55), "dur": 0.35 / speed},
        {"type": "path", "points": [[dx - 36, dy + 66], [dx + 36, dy + 66]], "color": "ink", "width": 8,
         "at": T(1.75), "dur": 0.15 / speed},
        {"type": "path", "points": [[dx - 30, dy + 82], [dx + 30, dy + 82]], "color": "ink", "width": 8,
         "at": T(1.8), "dur": 0.15 / speed},
        # beat 3: flash, title writes on, tagline
        *_burst(dx, dy, 112, 160, 10, T(2.0), T(2.45)),
        {"type": "text", "text": "Behind the Walls", "x": CX, "y": TITLE_Y, "size": 104, "color": "ink",
         "write": True, "at": T(2.0), "dur": 0.85 / speed},
        {"type": "text", "text": "Follow the spark.", "x": CX, "y": TAG_Y, "size": 46, "color": "ink",
         "at": T(2.75), "dur": 0.4 / speed},
    ]
    return els


if __name__ == "__main__":
    import json
    print(json.dumps(sting(), indent=1))
