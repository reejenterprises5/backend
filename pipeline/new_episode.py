#!/usr/bin/env python3
"""Scaffold a new episode folder.

    python3 pipeline/new_episode.py "how batteries work" --minutes 10
    python3 pipeline/new_episode.py "why the sky is blue" --minutes 1 --vertical   # 9:16 Short

state.json "vertical" is true with --vertical or when the topic says vertical/short
("... (vertical short)"), false with --landscape or otherwise. Change later with
`python3 pipeline/state.py EP set vertical true|false`.
"""
import argparse
import re
import sys

from common import EPISODES, STEPS, now, save_state, topic_says_vertical


def slugify(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:50]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("topic")
    ap.add_argument("--minutes", type=float, default=10)
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--vertical", action="store_true", help="9:16 Short (default: guessed from the topic)")
    g.add_argument("--landscape", action="store_true", help="16:9 even if the topic mentions 'short'")
    a = ap.parse_args()
    vertical = a.vertical or (not a.landscape and topic_says_vertical(a.topic))

    existing = sorted(p.name for p in EPISODES.glob("ep*") if p.is_dir())
    nums = [int(m.group(1)) for n in existing if (m := re.match(r"ep(\d+)", n))]
    num = max(nums, default=1) + 1  # Episode 1 was made before this system existed
    ep = EPISODES / f"ep{num:02d}-{slugify(a.topic)}"
    for sub in ("work/voice", "work/scenes", "work/frames", "work/renders", "final"):
        (ep / sub).mkdir(parents=True, exist_ok=True)
    save_state(ep, {
        "episode": num,
        "topic": a.topic,
        "target_minutes": a.minutes,
        "vertical": vertical,
        "created": now(),
        "step": "idea",
        "steps": {s: "pending" for s in STEPS},
        "approvals": {"outline": None, "script": None, "voice_preview": None, "final_watch": None},
        "log": [],
    })
    print(f"vertical: {str(vertical).lower()}", file=sys.stderr)
    print(ep)


if __name__ == "__main__":
    main()
