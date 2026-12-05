---
name: asset-cleanup
description: Delete the bulky work files of an episode (voice clips, scene renders, frames, narration) while keeping the final version and everything reusable (assets, outline, script, fact-check, scene specs), using the guarded pipeline/cleanup.py. Use after the owner approved the final video and it is saved, or to free disk space.
---

# Asset cleanup

## What stays / what goes
**Kept:** `EP/final/` (episode.mp4, episode-no-subs.mp4, captions.srt,
chapters.txt, script.md, qa-report.json, metadata.md, short.mp4 ...) and
`EP/state.json` (small history).
Also kept (owner rule 2026-12-05 - never delete anything other videos or other
channels might need): `EP/assets/` (photos, drawings, CREDITS.md) and every
small text/spec file (`*.md`, `*.json`, `*.txt`, `*.srt`: outline, script,
fact-check, script.json, scenes.json).
**Deleted:** `work/` (voice clips, previews, scene renders, frames, narration,
picture track) and other bulky generated media only.
**Never touched:** `channel/` (voice settings, lessons, analytics, `library/`),
`pipeline/`, `.claude/`, other episodes.
Reusable photos/drawings should ALSO be copied to `channel/library/` (with
credits) so they survive independently of any episode.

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
