#!/usr/bin/env bash
# v2 build: painted shots -> video, on the v1 voice + mix. Run through pipeline/heavy.sh
set -e; cd "$(dirname "$0")"
for i in 0 1 2 3; do python3 film.py video $i 4 & P="$P $!"; done; for p in $P; do wait $p; done
printf "file 'v2part%s.mp4'\n" 0 1 2 3 > work/list2.txt; cd work
ffmpeg -y -loglevel error -f concat -safe 0 -i list2.txt -i mix.wav -vf "ass=subs.ass" -af "loudnorm=I=-14:TP=-1.5:LRA=11" -ar 48000 -c:v libx264 -preset medium -crf 25 -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart ../final/silo-sample-v2.mp4
