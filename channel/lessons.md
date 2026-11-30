# Lessons

Newest first. `retrospective-coach` adds a section after every episode;
`performance-analyst` adds audience lessons. Read before starting an episode.

## Host character (owner, 2026-11-28)
- From Episode 3 every video is explained by **Ada**, a nerdy stick woman (`host`
  element), with an intro after the hook and an outro asking viewers to subscribe.
  Episodes 1-2 stay as they are. Rules: `channel/character.md`.

## Hook rule (owner, 2026-11-28)
- Every video opens: "You've used X your whole life, but have you ever wondered...? Most people think..., but the reality is completely different." See `channel/hook-examples.md`. Applies from Episode 2 on; Episode 1 unchanged.

## Voice decision (2026-11-28)
- Owner listened to the cloned voice and prefers the original Episode 1 AI voice:
  **Kokoro `af_heart`, speed 0.85**. Use it for all episodes unless the owner says otherwise.
- Kokoro runs ~1 s per line on CPU (vs ~1 h per episode for Chatterbox), so step 3 now takes minutes.
- Kokoro is deterministic: retake a bad line by nudging speed or fixing the text, not by re-running.
- Whisper writes numbers as digits - the voice checker converts them before comparing.

## Episode 2 - How Batteries Really Work (and Why They Die in a Drawer) (2026-11-30)
_Retrospective run 2 days after delivery. `work/` (voice `qa.json`, `frames/layout-issues.json`) was already gone with the session, so voice and layout details come from `state.json`, git history, `final/qa-report.json` and `improvement-log.md`._
- **Time:** 04:13 to 09:15 on 2026-11-28 = 5.0 h wall clock. Claude work about 76 min, all inside guide budgets: idea 3 min (guide 10), script + fact-check 8 (20), voice 3 (~60), voice check 3 (15), visuals 47 (60-120), assembly 3 (20), final check 9 (5). Owner time at gates: outline 28 min, script 29 min, voice preview 19 min (76 min in total), then 2 h 27 min until the final watch. **Slowest Claude step: visuals (47 min)**, because 49 scenes were hand-written in `scenes-src/` (about 940 lines). **Only step over budget: final check (9 vs 5 min)**, because of the subtitle-overlap fix.
- **Length:** 888.8 s = 14:49 against a 15:00 target (-1.3%). 49 paragraphs became 49 scenes. Timing was built from the final voice, and video, audio and plan lengths match within 0.1 s.
- **Voice:** 1 of 49 lines flagged by `check_voice` (05:28). Which line it was and why was lost with `qa.json`, because the state log records only a count. Commit `acb659f` says "voice QA passed" although the log says 1 line needed regenerating. The only regeneration logged is p001 (the new hook opening), which passed a `--only` re-check. If the flagged line was not p001, it was accepted with no recorded reason. Kokoro generated all 49 lines in under 3 min, so a retake costs seconds. The cost is in tracking, not in generating.
- **Script / hook:** The owner's hook rule arrived at the script gate (saved in `03129ca`), after the outline was approved with the old opening ("Nothing inside a battery spins"). The opening was only rewritten at the voice preview, so p001 had to be re-recorded and re-checked and its Visual line rewritten (4 beats). From Episode 3 on, the skills require the hook, but no tool checks for it.
- **Fact-check:** 65 claims, 4 fixed, 2 left to the owner (#28 solvent wording, #55 battery health). The owner kept them as written. The fact-checker has no shell, so it could not run `prep_script` (the manager ran it right after: 0 warnings). Fact-check #64 suggested an on-screen label, "over a billion times heavier". It was missed in the first render and fixed afterwards (`27b4dc5`, 1 extra render of p035).
- **Visuals:** First render passed the layout checker, but final QA (frame review) found subtitles covering drawings in p027 (tag) and p020 (label). Root cause: the checker kept clear only the bottom 140 px, while real 2-line burned subtitles take up x 536-1382, y 902-996. Fixed in `render_scenes.py` with `SUB_BOX` (420, 880, 1500, 1010). 7 scenes moved up 27-43 px (p002 p010 p015 p020 p027 p043 p049), then re-rendered and re-assembled, and QA passed. Cost about 9 min.
- **Infra:** The Git LFS push of the finals was blocked until `lfs.github.com` was allowed (owner approved). That is now permanent.
- **Owner feedback:** Outline: hook verb "moves" became "spins", and title option 1 was chosen. Script: approved as is. Voice: "voice is good", opening changed to the hook formula. Final: "Perfect".
- **Keep doing:** Kokoro af_heart 0.85 (whole voice step in 6 min). Write narration with no digits and spell names for speech ("Lee" spoken, "Li" on screen); the voice checker gave no number or name failures. Build timing from the final voice only. Claude reviews frames by eye at final QA, which caught the bug the automated checker missed. Fact-check with a claims table and sources. Commit after every step. The run had 17 ep02 commits, so the timeline could be rebuilt even with `work/` gone.

### Proposals for pipeline-optimizer
1. **Make QA results last beyond `work/`.** `check_voice.py` should write the failing ids and reasons to the state log (e.g. `check_voice: 1 bad: p017 word error 12%`), not just a count. `render_scenes.py` should do the same with a short summary of `layout-issues.json` (count + scene ids). The manager should log how each flagged line was resolved (regenerated / accepted as false positive + why) before marking voice_check done. Evidence: the ep02 retrospective could not tell which line failed or why, and the commit message and log disagree. Gain: retrospectives get real voice and layout patterns even if run late, and no flagged line is silently passed.
2. **Hook check in `prep_script.py`.** WARN when the first paragraph lacks the owner's three beats ("your whole life"/"every day" ... "have you ever wondered" ... "Most people think" ... "the reality is completely different"; allow loose matching). Evidence: the ep02 opening was rewritten at the voice gate, forcing a re-record, a re-check and a new 4-beat Visual line. Gain: a missing hook is caught before the outline or script gate, so no rework after approval.
3. **Visual-artist reads fact-check rows for Visual lines.** Before writing `scenes-src`, list every fact-check row whose paragraph says "(Visual)" or whose suggested wording applies to on-screen text, and apply them. Evidence: fact-check #64 label wording was missed in the first render, so p035 was rendered twice. Gain: one fewer render pass, and on-screen text matches the checked facts the first time.
4. **Derive `SUB_BOX` from the subtitle style instead of hard-coding it,** or add a check in `assemble.py`/final QA that fails if the subtitle font size, line count or margin changes without `SUB_BOX` being updated. Also add a test to keep the ep02 regression from coming back: an element at y 900 must be flagged. Evidence: the old 140 px band let 7 overlapping scenes through to final QA, and the new box is a measured constant that will go stale if the subtitle style changes. Gain: subtitle overlap caught at render time, so final check stays within its 5 min budget.
5. **Run the retrospective right after the final-watch approval, in the same session** (add it to the delivery step in `episode-pipeline` and `yt-channel-manager`, before packaging and thumbnails). Evidence: the ep02 retrospective ran 2 days later and `work/` was already gone. Gain: the full `qa.json` and `layout-issues.json` are available, as the retrospective skill expects.
6. (Small) **Let the fact-checker run `prep_script.py`**: Bash restricted to `python3 pipeline/prep_script.py *`, or the manager always runs it as part of the fact-check step and the skill says so. Evidence: the ep02 fact-check notes "could not be run (no shell tool)". Gain: the fact-check hands back a script with 0 warnings already confirmed.

## Reference: Louisiana Purchase Short (19M views) - 2026-11-29
- Techniques adopted: expectation flip, domino-chain twist, two sides with needs,
  human-scale payoff number, number + famous name in the title, complete mini-story
  Shorts. Full notes: `channel/references/ref-001-louisiana-purchase-short.md`.

## Reference: "Why They Put Tires on a Train" Short - 2026-11-29
- Techniques: odd pairing in the title, a person with something to lose, a setback
  before the twist, history-engineering oddities. Notes: `channel/references/ref-002-*`.

## Audience
### First public check (2026-11-30, public page only - no Studio data yet)
Channel "Behind the walls." (@Behindthewalls-121), 4 long videos, all 14-15 min, all posted within ~2 days:
| Video | Age | Views | Thumbnail |
|---|---|---|---|
| You haven't really receiving electrons!! #electricity ... | 2d | 25 | auto frame from the video, no text |
| Why does our phone battery dies even when not used?? | 1d | 7 | AI photo style, not channel style |
| You'll never fear elevators after this!! #elevators ... | 1d | 9 | AI photo style |
| Why do we need water towers in modern day? #water ... | 10h | 4 | AI photo style |
- Too early to judge: YouTube needs ~1-2 weeks per video. Views per day are about the same across videos, so there is no real decline yet.
- Titles: fix grammar before upload (dies -> die, "haven't really receiving"), no hashtags or !!/?? in titles (hashtags go in the description), include the search phrase.
- Thumbnails: always make a custom one; never the auto frame. Match the video's look (stickman, off-white, orange spark): photo-real AI thumbnails promise a different video, and viewers who click leave early.
- Title and thumbnail must say the same promise (elevator: "never fear" vs "refuse to fall").
- Intro: get to the content within ~30 s; don't refer to earlier episodes in the hook.
- Next: connect the channel to vidIQ or send Studio numbers (impressions, CTR, avg view duration, retention) after 7 days.

## Episode 1 (from the production guide; the voice notes apply to the cloned voice, no longer used)
- **Voice sample sets the tone.** A sample read from a script gave a flat clone;
  settings could only partly fix it. Use a lively, unscripted 20-30 s sample.
- **Version 3 is the sweet spot.** Exaggeration 0.8 sounded right; 1.1 was over the top.
- **Time visuals to the final voice.** Animating to a placeholder voice forced a
  re-timing pass that sped scenes up by up to 1.5x.
- **Run one heavy job at a time.** Two jobs sharing the 4 CPU cores slowed both by more than 10x.
- **Share files via Google Drive** with "Anyone with the link"; private links can't be downloaded.
- **Download deliverables right away** - session files are deleted when the session
  ends, until GitHub access is fixed.
- **Very short lines** like "They spin." are the usual voice problem - merge or extend them.
