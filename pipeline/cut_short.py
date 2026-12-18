#!/usr/bin/env python3
"""Optional extra: cut a vertical 9:16 short from the final episode.

    python3 pipeline/cut_short.py EP --start 132.5 --end 178 [--x-center 960]
Output: final/short.mp4 (1080x1920, subtitles from the burned version)
"""
import argparse

from common import episode_dir, episode_format, run


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("episode")
    ap.add_argument("--start", type=float, required=True)
    ap.add_argument("--end", type=float, required=True)
    ap.add_argument("--x-center", type=int, default=960, help="horizontal centre of the 9:16 crop in the 1920 frame")
    a = ap.parse_args()
    if not 0 < a.end - a.start <= 60:
        raise SystemExit("shorts must be 60 seconds or less")
    ep = episode_dir(a.episode)
    if episode_format(ep) == "short_vertical":
        raise SystemExit("this episode is already a vertical Short: post final/episode.mp4 as is")
    src = ep / "final" / "episode.mp4"
    cw = 608  # 1080 * 9/16
    x = max(0, min(1920 - cw, a.x_center - cw // 2))
    # crop the drawing area, then pad top/bottom on the channel's off-white
    vf = f"crop={cw}:1080:{x}:0,scale=1080:-2,pad=1080:1920:0:(1920-ih)/2:color=0xF7F4EC"
    run(["ffmpeg", "-y", "-v", "error", "-ss", a.start, "-to", a.end, "-i", src, "-vf", vf,
         "-c:v", "libx264", "-crf", "19", "-preset", "medium", "-c:a", "aac", "-b:a", "192k",
         "-movflags", "+faststart", ep / "final" / "short.mp4"])
    print(ep / "final" / "short.mp4")


if __name__ == "__main__":
    main()
