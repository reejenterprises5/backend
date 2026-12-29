#!/usr/bin/env bash
# chunks + mix + subtitles -> final/ . Run through pipeline/heavy.sh
set -e; cd "$(dirname "$0")/../work"; mkdir -p ../final
ls chunks/*.mp4 | grep -v tmp | sed "s/.*/file '&'/" > list.txt
A="loudnorm=I=-14:TP=-1.5:LRA=11"; X="-c:v libx264 -preset medium -crf 24 -maxrate 6M -bufsize 12M -pix_fmt yuv420p -movflags +faststart"
[ -f mix.m4a ] || ffmpeg -y -loglevel error -i mix.wav -af "$A" -ar 48000 -c:a aac -b:a 192k mix.m4a
ffmpeg -y -loglevel error -f concat -safe 0 -i list.txt -i mix.m4a -vf ass=subs.ass $X -c:a copy -shortest ../final/episode.mp4
ffmpeg -y -loglevel error -f concat -safe 0 -i list.txt -i mix.m4a $X -c:a copy -shortest ../final/episode-no-subs.mp4
cp captions.srt ../final/captions.srt; ls -la ../final
