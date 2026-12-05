#!/usr/bin/env python3
"""Scaffold a new episode folder.

    python3 pipeline/new_episode.py "how batteries work" --minutes 10
    python3 pipeline/new_episode.py "zz test" --minutes 1 --scratch   # test episode: episodes/scratch-zz-test, no number
"""
import argparse
import re
import sys

from common import CHANNEL, EPISODES, STEPS, now, save_state


def slugify(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:50]


def history_files():
    """Files that record episodes already made. channel/ideas.md is NOT included: it names future episodes
    ("a good Ep 8"), which would push the number up."""
    return [CHANNEL / "lessons.md", CHANNEL / "improvement-log.md", *sorted((CHANNEL / "analytics").glob("*"))]


MAX_REAL_EPISODE = 50   # a mention >= 50 is a scratch/test number (ep99), not a real episode


def mentioned_episode_numbers(files) -> list[int]:
    """Episode numbers named in history files, ignoring scratch/test mentions: lines containing 'scratch'
    and any number >= MAX_REAL_EPISODE (Ep7 was once numbered 100 because the log mentions a scratch 'ep99')."""
    out = []
    for f in files:
        for line in f.read_text(errors="ignore").splitlines():
            if re.search(r"scratch", line, re.I):
                continue
            for m in re.finditer(r"\bEp(?:isode)?[ _-]?0*(\d{1,3})\b", line, re.I):
                if int(m.group(1)) < MAX_REAL_EPISODE:
                    out.append(int(m.group(1)))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("topic")
    ap.add_argument("--minutes", type=float, default=10)
    ap.add_argument("--number", type=int, help="episode number to use (default: highest of the episode folders "
                                               "and the episode numbers mentioned in channel/ files, plus 1)")
    ap.add_argument("--scratch", action="store_true", help="test episode for tool tests: folder episodes/scratch-<slug>, "
                    "takes no episode number, never affects numbering (delete it yourself when done)")
    a = ap.parse_args()

    if a.scratch:
        ep = EPISODES / f"scratch-{slugify(a.topic)}"
        if ep.exists():
            sys.exit(f"{ep.name} already exists (remove your old scratch folder first)")
        make_episode(ep, None, a.topic, a.minutes)
        print(ep)
        return

    existing = sorted(p.name for p in EPISODES.glob("ep*") if p.is_dir())
    nums = [int(m.group(1)) for n in existing if (m := re.match(r"ep(\d+)", n))]
    # Episode 1 was made before this system existed. Folders can be cleaned away, so also look at the
    # numbers the channel history files mention ("Episode 6", "Ep06"): Ep6 was once numbered 03 because only ep02 existed.
    mentioned = mentioned_episode_numbers([f for f in history_files() if f.is_file()])
    highest = max(nums + mentioned, default=1)
    num = a.number or highest + 1
    if a.number is None:
        print(f"episode number {num}: highest folder {max(nums, default=1)}, highest mentioned in channel history "
              f"{max(mentioned, default=1)}", file=sys.stderr)
    gaps = [n for n in range(2, num) if n not in nums]
    if gaps:
        print(f"WARN no folder for episode(s) {gaps[:8]}{'...' if len(gaps) > 8 else ''} (cleaned or never made); check the number is right "
              f"(override with --number N)", file=sys.stderr)
    if any(n == num for n in nums):
        sys.exit(f"episode {num} already exists in episodes/")
    ep = EPISODES / f"ep{num:02d}-{slugify(a.topic)}"
    make_episode(ep, num, a.topic, a.minutes)
    print(ep)


def make_episode(ep, num, topic, minutes):
    for sub in ("work/voice", "work/scenes", "work/frames", "work/renders", "final"):
        (ep / sub).mkdir(parents=True, exist_ok=True)
    save_state(ep, {
        "episode": num,
        "topic": topic,
        "target_minutes": minutes,
        "created": now(),
        "step": "idea",
        "steps": {s: "pending" for s in STEPS},
        "approvals": {"outline": None, "script": None, "voice_preview": None, "final_watch": None},
        "log": [],
    })


if __name__ == "__main__":
    main()
