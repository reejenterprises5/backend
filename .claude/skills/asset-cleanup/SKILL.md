---
name: asset-cleanup
description: Delete every material used to make an episode (voice clips, scene renders, frames, narration, outline, working script, scene specs) so only the final version remains, using the guarded pipeline/cleanup.py. Use after the owner approved the final video and it is saved, or to free disk space.
---

# Asset cleanup

## What stays / what goes
**Kept:** `EP/final/` (episode.mp4, episode-no-subs.mp4, captions.srt,
chapters.txt, script.md, qa-report.json, metadata.md, short.mp4 ...) and
`EP/state.json` (small history).
**Deleted:** `work/` (voice clips, previews, scene renders, frames, narration,
picture track), `01-outline.md`, `02-script.md`, `02-factcheck.md`,
`script.json`, `scenes.json`, and anything else in the episode folder.
**Never touched:** `channel/` (voice settings, lessons, analytics), `pipeline/`,
`.claude/`, other episodes.

## Order (things that need work/ must finish first)
1. shorts-editor (if a short is wanted)
2. retrospective-coach
3. delivery-manager has pushed `final/`
4. owner approved `final_watch`

## Run
```bash
python3 pipeline/cleanup.py EP            # dry run: shows KEEP / DELETE / BLOCKED
```
Show the manager the output. If there are no BLOCKED lines:
```bash
python3 pipeline/cleanup.py EP --yes
git add -A EP && git commit -m "EP: cleanup - keep final version only" && git push
```
Blocked because final/ isn't pushed (e.g. GitHub not set up) -> only if the
manager says the owner confirmed they downloaded the finals:
`python3 pipeline/cleanup.py EP --yes --allow-uncommitted`.

## Sweep all delivered episodes
```bash
for ep in episodes/ep*/; do python3 pipeline/cleanup.py "$ep"; done   # dry runs
```
Then `--yes` only on the ones that aren't BLOCKED.

Never delete with `rm` directly; never delete `final/`.
