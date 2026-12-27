#!/usr/bin/env bash
# Full build: voice.py -> sound.py -> render -> mux. Run through pipeline/heavy.sh
set -e; cd "$(dirname "$0")"
for i in 0 1 2 3; do node render.js video $i 4 & P="$P $!"; done; for p in $P; do wait $p; done
printf "file 'part%s.mp4'\n" 0 1 2 3 > work/list.txt; mkdir -p final; cd work
ffmpeg -y -loglevel error -f concat -safe 0 -i list.txt -i mix.wav -vf "ass=subs.ass" -af "loudnorm=I=-14:TP=-1.5:LRA=11" -ar 48000 -c:v libx264 -preset medium -crf 20 -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart ../final/silo-sample.mp4
cp captions.srt ../final/
