#!/bin/bash
# Render every non-reuse shot (skips ones already rendered). One heavy job at a time via heavy.sh.
cd "$(dirname "$0")/work" && mkdir -p renders
for f in $(python3 -c "import json;print(' '.join(s['shot'] for s in json.load(open('timeline.json')) if s['type']!='reuse'))"); do
  [ -s renders/$f.mp4 ] && continue
  echo "== $f $(date +%T)"
  /home/user/backend/pipeline/heavy.sh python3 /home/user/backend/anime/engine/shot_render.py shots/$f.json renders/$f.mp4 2>&1 | tail -2
done
echo ALL_DONE
