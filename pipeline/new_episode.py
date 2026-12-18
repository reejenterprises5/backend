#!/usr/bin/env python3
"""Scaffold a new episode folder.

    python3 pipeline/new_episode.py "how batteries work" --minutes 10
    python3 pipeline/new_episode.py "are we alone" --number 14 --format short_vertical

--number N   use this episode number (the default "highest existing folder + 1"
             is wrong after cleanup removes old episode folders - ep13 lesson).
--format     long_horizontal (default, 1920x1080) or short_vertical (1080x1920
             Short: target 1 min unless --minutes is given). Stored in state.json
             from the start, so every tool uses the right frame size and QA checks.
"""
import argparse
import re

import sys

from common import DEFAULT_FORMAT, EPISODES, FORMATS, STEPS, now, save_state


def slugify(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:50]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("topic")
    ap.add_argument("--minutes", type=float, default=None, help="target length (default 10, or 1 for a Short)")
    ap.add_argument("--number", type=int, default=None, help="explicit episode number")
    ap.add_argument("--format", choices=list(FORMATS), default=DEFAULT_FORMAT)
    a = ap.parse_args()
    if a.minutes is None:
        a.minutes = 1.0 if a.format == "short_vertical" else 10.0

    existing = sorted(p.name for p in EPISODES.glob("ep*") if p.is_dir())
    nums = [int(m.group(1)) for n in existing if (m := re.match(r"ep(\d+)", n))]
    if a.number is not None:
        if a.number < 1:
            sys.exit("--number must be 1 or more")
        if a.number in nums:
            sys.exit(f"episode number {a.number} is already used: "
                     + ", ".join(n for n in existing if re.match(rf"ep0*{a.number}(?!\d)", n)))
        num = a.number
    else:
        num = max(nums, default=1) + 1  # Episode 1 was made before this system existed
    ep = EPISODES / f"ep{num:02d}-{slugify(a.topic)}"
    for sub in ("work/voice", "work/scenes", "work/frames", "work/renders", "final"):
        (ep / sub).mkdir(parents=True, exist_ok=True)
    save_state(ep, {
        "episode": num,
        "topic": a.topic,
        "target_minutes": a.minutes,
        "format": a.format,
        "created": now(),
        "step": "idea",
        "steps": {s: "pending" for s in STEPS},
        "approvals": {"outline": None, "script": None, "voice_preview": None, "final_watch": None},
        "log": [],
    })
    print(ep)


if __name__ == "__main__":
    main()
