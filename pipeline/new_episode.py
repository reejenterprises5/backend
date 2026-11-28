#!/usr/bin/env python3
"""Scaffold a new episode folder.

    python3 pipeline/new_episode.py "how batteries work" --minutes 10
"""
import argparse
import re

from common import EPISODES, STEPS, now, save_state


def slugify(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:50]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("topic")
    ap.add_argument("--minutes", type=float, default=10)
    a = ap.parse_args()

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
        "created": now(),
        "step": "idea",
        "steps": {s: "pending" for s in STEPS},
        "approvals": {"outline": None, "script": None, "voice_preview": None, "final_watch": None},
        "log": [],
    })
    print(ep)


if __name__ == "__main__":
    main()
