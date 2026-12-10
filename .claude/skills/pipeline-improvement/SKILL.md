---
name: pipeline-improvement
description: Safely turn lessons, analytics and retrospective proposals into tested improvements to the skills, agent prompts and pipeline scripts, with every change logged and reversible. Use after a retrospective or when a step keeps failing or is slow.
---

# Pipeline improvement

## Process (one change at a time)
1. Pick the highest-value proposal from `channel/lessons.md` /
   `channel/analytics/`. Write down the evidence and the expected gain.
2. Make the smallest change that delivers it:
   - writing/structure lessons -> `script-writing`, `idea-outline`, `channel-style` skills, `channel/style-guide.md`
   - recurring QA failures -> checks in `check_voice.py`, `render_scenes.py`, `final_check.py`
   - slowness -> `pipeline/*.py` (caching, fewer encodes), never by running jobs in parallel
   - new visual needs -> `stickman.py` + `stickman-visuals` element table
3. **Test** on a scratch episode (fake voice works for everything but steps 3-4):
   ```bash
   EP=$(python3 pipeline/new_episode.py "zz test" --minutes 1)
   # write a 3-4 paragraph 02-script.md and scenes.json, then:
   python3 pipeline/prep_script.py $EP
   for p in p001 p002 p003; do ffmpeg -v error -f lavfi -i sine=d=3 -ar 24000 $EP/work/voice/$p.wav; done
   python3 pipeline/build_timing.py $EP && python3 pipeline/render_scenes.py $EP --check \
     && python3 pipeline/render_scenes.py $EP --ss 1 && python3 pipeline/assemble.py $EP && python3 pipeline/final_check.py $EP
   rm -rf "$EP"      # scratch only - created by you in this test
   ```
   Renderer changes (`stickman.py`, `render_scenes.py`): also run the regression check, which
   renders ~900 frames (library templates + every episode's scenes.json) with the last commit and
   with your working tree and pixel-diffs them (~6 min at ss 2; `--ss 1`, `--templates` or
   `--episodes ep08 ep09` for a quick pass). Every difference must be an intended one:
   ```bash
   pipeline/heavy.sh python3 pipeline/render_regress.py [--ref <commit>] [--out <scratch dir>]
   ```
4. Log in `channel/improvement-log.md`: date, change, why (evidence), files,
   how tested, how to roll back (commit hash).
5. Commit: `improve: <what>`.

## Off-limits without the owner's OK (write a proposal for the manager instead)
`.claude/settings.json` permissions; the approval gates; `cleanup.py` safety
rules; voice settings (Kokoro af_heart, speed 0.85); the `yt-channel-manager` and
`asset-cleaner` agents; anything that publishes or spends money.

## Measure
Next episode's retrospective must say whether the change helped. If not, revert it.
