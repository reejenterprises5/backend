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
small text/spec/code file (`*.md`, `*.json`, `*.txt`, `*.srt`, `*.py`, `*.sh`:
outline, script, fact-check, script.json, scenes.json, helper scripts) ANYWHERE
in the episode, including inside `work/` (since 2026-12-09; the dry run lists
them as `KEEP ... (text/code)`).
**Deleted:** the media inside `work/` and the episode root (voice clips, previews,
scene renders, frames, narration, picture track), then folders left empty.
**Never touched:** `channel/` (voice settings, lessons, analytics, `library/`),
`pipeline/`, `.claude/`, other episodes.
Reusable photos/drawings should ALSO be copied to `channel/library/` (with
credits) so they survive independently of any episode.

## Order (things that need work/ must finish first)
0. **Commit helper scripts to the episode folder before cleanup.** Any generator
   or helper (e.g. `make_scenes.py`) written during production goes to the
   episode root and is committed + pushed BEFORE the dry run (Ep 8 lost
   `work/make_scenes.py` because it was never committed). cleanup.py now keeps
   `*.py`/`*.sh` too, but `work/` is git-ignored: only the committed copy at the
   episode root is backed up.
1. shorts-editor (if a short is wanted)
2. retrospective-coach
3. delivery-manager has pushed `final/`
4. owner approved `final_watch`

## Run
```bash
python3 pipeline/cleanup.py EP            # dry run: shows KEEP / DELETE / BLOCKED
```
Show the manager the output. Check the KEEP lines include every helper script
and spec; anything else useful that is listed under DELETE -> stop and ask.
If there are no BLOCKED lines:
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
