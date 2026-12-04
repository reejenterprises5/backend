# Lessons

Newest first. `retrospective-coach` adds a section after every episode;
`performance-analyst` adds audience lessons. Read before starting an episode.

## Episode 6 - How a touchscreen knows where you tapped (2026-12-04)
- Time: machine work about 2.2 h from outline approval (13:27) to final check (21:25 next block), excluding owner waits: idea 1 min (13:14), script 4 min after outline OK, voice 11 min (13:32-13:43, includes the voice switch), voice check 3 min, visuals 31 min wall clock in the log (20:46-21:17; about 19 min of that was the scene render), assembly 3 min, final check 2 min. Owner waits dominated the calendar: about 7 h before the voice-preview approval (13:46 -> 20:46) and about 11 h before final watch (21:25 -> 08:38). Slowest step: visuals, because 36 scenes with move tweens render serially on 4 CPUs.
- Voice: 0/36 lines failed QA (qa.json all ok, worst error 0.04 on p006). The cost was not retakes but the mid-episode voice change: the owner switched af_heart -> am_adam 0.9 (Ep6 only) after af_heart lines already existed; those ~15 lines were discarded, one job was killed, and the per-episode override had to be passed by hand on every retake (--voice am_adam --speed 0.9) because config.json holds only the channel default. Risk: a retake without flags silently produces af_heart.
- Length: 8:25 narration (505 s with outro) vs the 10 min target. am_adam 0.9 reads faster than af_heart 0.85 and the script word count was sized for the old voice. Target minutes must be converted to words with the voice's measured words/min.
- Visuals: new capabilities worked (move tween, SFX x20 cues none skipped, intro/outro, pip element). `render_scenes.py --check` reported nothing (layout-issues.json is []), yet contact-sheet review found label overlaps in p006 and p021. The check does not cover every label vs. element case. Outro card (static, empty end-screen circles) does not match the script's VISUAL note; the final-QA agent first misread it, so the card needs an on-screen text or a spec the QA agent can compare with.
- Audio: loudness -15.8 LUFS vs -14 target (PASS only within the +-2 tolerance); single-pass loudnorm with SFX and a 10 s silent outro undershoots. Claude cannot hear audio: voice, SFX and jingle quality are unjudged and rest on the owner.
- Research and process gaps: outline agent did not read the Ep2 script (risk of repeating hooks and jokes); fact-checker had no shell so it could not run pipeline tools; vidIQ had no credits, so competition research is unmeasured; episode numbering restarted at 03 because only ep02 existed in the folder; voice_preview.py cannot pick specific lines, so the preview is generic rather than the lines most likely to fail.
- Open owner decisions: intro used or not (assembly.json shows intro 0.0, outro 12.0, so the intro was skipped), channel name (brand.json empty), real next-episode teaser (placeholder line shipped), SFX trim.
- Owner feedback: asked at the outline gate for fun tone, animated clips, SFX, intro, outro; accepted script with recommended defaults; chose am_adam at voice time; approved final with "finish and send".
- Keep doing: outline-time capability requests that become reusable tools; the contact-sheet review (it caught what --check missed); voice QA with digits-to-words (0 failures); one heavy job at a time; Claude noting honestly that it cannot hear.
### Proposals for pipeline-optimizer
1. Per-episode voice override in state.json or `episodes/EP/voice.json` read by generate_voice.py, check_voice.py and voice_preview.py, with the voice printed in every log line - evidence: Ep6 retakes needed manual flags, ~15 lines wasted - gain: no accidental wrong-voice retake, and a voice switch regenerates only once. Also make generate_voice.py refuse to mix voices in one work/voice folder (or auto-clear on voice change).
2. voice_preview.py `--lines p003,p017` plus default of picking the longest, a name-heavy and a number-heavy line - evidence: could not choose lines - gain: owner hears the risky lines at the gate and decides the voice before 36 lines are made. Ask for the voice choice at the outline gate.
3. Convert target length to words: in prep_script.py, print estimated minutes from the active voice's words/min (calibrate from the last episode's timing.json) and warn if more than 10% off target - evidence: 8:25 vs 10:00 - gain: no short episode after a voice/speed change.
4. Two-pass loudnorm (measure, then apply linear gain with true-peak limit) in assemble.py, measured on narration plus SFX only, not the silent outro - evidence: -15.8 vs -14 LUFS - gain: hits target, drops the YouTube quietness note.
5. Extend `render_scenes.py --check` to compare every text label box against all elements and every moved path, and add a `--contact-sheet` output that marks flagged boxes; add p006 and p021 of Ep6 as regression fixtures - evidence: layout-issues.json empty but two overlaps found by eye - gain: fewer manual fix loops.
6. Speed up visuals: render scenes in a cache keyed by a hash of each scene's JSON so a text fix re-renders one scene, and report per-scene render seconds - evidence: 19 to 31 min render, only 2 scenes re-rendered after fixes - gain: faster iteration; still one heavy job at a time through heavy.sh.
7. final_check.py: compare outro card and intro against the planned VISUAL note, or require the outro to have a text field the QA agent can read; add silence detection that flags more than 3 s of digital silence unless the outro is marked end-screen - evidence: QA agent misread the outro; 10 s silence found by hand - gain: fewer false QA notes.
8. Agent prompts (not code): outline agent must list previous scripts read (ep02 skipped), fact-checker given Bash for pipeline checks, and the manager asked to flag missing vidIQ credits as "competition research unmeasured" in the outline. Episode numbering: pipeline/state.py should take next number from max(existing ep folders, channel history) and warn that ep03-05 are absent - evidence: Ep6 was created while the folder only held ep02, numbered 03 in the outline - gain: no numbering confusion in titles and chapters.
9. Decisions file: move intro on/off, channel name and teaser text into channel/brand.json with a `required_before_final` list that final_check.py fails on when the teaser contains "placeholder" or the name is empty - gain: placeholders cannot ship unnoticed.

## Hook rule (owner, 2026-11-28)
- Every video opens: "You've used X your whole life, but have you ever wondered...? Most people think..., but the reality is completely different." See `channel/hook-examples.md`. Applies from Episode 2 on; Episode 1 unchanged.

## Voice decision (2026-11-28)
- Owner listened to the cloned voice and prefers the original Episode 1 AI voice:
  **Kokoro `af_heart`, speed 0.85**. Use it for all episodes unless the owner says otherwise.
- Kokoro runs ~1 s per line on CPU (vs ~1 h per episode for Chatterbox), so step 3 now takes minutes.
- Kokoro is deterministic: retake a bad line by nudging speed or fixing the text, not by re-running.
- Whisper writes numbers as digits - the voice checker converts them before comparing.

## Audience
_(filled in from analytics)_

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
