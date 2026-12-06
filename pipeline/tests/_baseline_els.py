"""Fixed set of OLD-style elements; test_ep8_elements.py compares a render of it with a hash taken before the Ep8 changes."""
OLD_ELS = (
    [{"type": "stickman", "x": 200 + 160 * i, "y": 700, "h": 300, "pose": p, "mood": m}
     for i, (p, m) in enumerate([("stand", "smile"), ("wave", "smile"), ("point_right", "surprised"), ("point_left", "none"),
                                 ("think", "smile"), ("cheer", "smile"), ("shrug", "smile"), ("sit", "smile"),
                                 ("walk", "smile"), ("hold", "smile")])]
    + [{"type": "stickman", "x": 1700, "y": 900, "h": 300, "pose": "stand", "flip": True},
       {"type": "spark", "x": 300, "y": 300, "r": 60}, {"type": "pip", "x": 600, "y": 300, "r": 60, "mood": "surprised"},
       {"type": "text", "text": "hello", "x": 900, "y": 200, "underline": True},
       {"type": "label", "text": "lab", "x": 1200, "y": 300, "to": [1200, 420]},
       {"type": "arrow", "from": [100, 100], "to": [500, 150]}, {"type": "box", "xy": [1300, 100, 1600, 250], "label": "b"},
       {"type": "circle", "x": 1500, "y": 400, "r": 50, "label": "c"},
       {"type": "path", "points": [[100, 800], [400, 850], [700, 800]]}]
)
