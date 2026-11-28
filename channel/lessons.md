# Lessons

Newest first. `retrospective-coach` adds a section after every episode;
`performance-analyst` adds audience lessons. Read before starting an episode.

## Episode 3 - The Terrifying Reality: Why Elevators Can't Plummet (2026-11-28)
- **Time:** Claude work ~1 h 20 min vs guide 3-4 h. Wall clock was 5 h 25 min (06:18-11:43), and ~4 h of that was waiting at owner gates: outline 13 min, script ~1 h 30 min, voice preview 18 min, final watch ~2 h 06 min. Step times: outline ~2.5 min (guide 10), script + fact-check + 4 fixes ~17 min (guide 20), voice 2 min 46 s for 57 lines (guide ~60), voice QA ~3 min (guide 15), visuals ~47 min incl. ~15 min render (guide 60-120), assembly 2 min 37 s (guide 20), final QA ~2.5 min (guide 5).
- **Slowest step:** visuals (~32 min of design + ~15 min render). It was slow because the library could not draw elevators, so the visual-artist added 6 element types (cross, scissors, wheel, gauge, doors, group) and wrote a 1,127-line scene generator (`episodes/ep03-.../build_scenes.py`). The first `--check` reported 164 issues, mostly false alarms, and each one had to be triaged. Next time, reuse those elements and the generator's patterns for any shaft or vehicle scene.
- **Setup false alarm:** the manager tested `import kokoro`, which fails because the package is `kokoro_onnx`. That triggered a needless setup-engineer run. Check readiness only with the commands in the `environment-setup` skill (`from kokoro_onnx import Kokoro`, which is correct there). Setup verification needs no approval, so run it while waiting at the outline or script gate, not after approval.
- **Length:** script.json estimated 15.2 min (2,279 words at 150 wpm). Kokoro af_heart at 0.85 actually read **163.8 wpm** (834.8 s of speech for 2,279 words), so the voice was 13.9 min and the final with pauses was 14:25 (865 s, so **~158 wpm including pauses**). For a 15-min final, write ~2,370 words, not 2,250.
- **Voice:** 0/57 lines retaken; all 57 passed on the first run, and the worst word error was 6.2%. Nearly all the leftover "errors" were checker noise:
  - ordinals and number forms: "fortieth"/"40th", "a hundred and twenty"/"120", "fifty percent"/"50"
  - UK/US spelling: metres/meters, realised/realized
  - compounds: doorstop/"door stop", see-saw/seesaw, any one/anyone
  - homophones: brake/break x4, wear/were, pull/pole

  The one real risk was the **name "Elisha" heard as "Alicia" (p006)**. It passed automatically because one wrong word in a long line is under the 8% threshold. The inspector put that line in the preview by hand (`voice_preview.py` picks only the hook + middle lines), and the owner approved the pronunciation. Rule: every line with a proper name goes into the owner preview. Claude cannot hear audio, so the owner's ear is the only check on names.
- **Visuals / final QA:** two minor issues, accepted by the owner:
  1. Burned-in subtitles covered the bottom of shaft drawings (p017/p027/p032/p035/p038/p055). The skill and checker allow drawing down to y 940, but 152 of 206 cues are two lines, and two-line subtitles reach up to about y 875 (estimate: FontSize 13 x 3.75 scale, MarginV 22). Example: p039's shaft floor is at y 900. **Keep drawings at or above y 860** (bottom ~20% clear).
  2. Empty beats. p039 has nothing on screen for its first 2.1 s (9:22). p049 shows a "US, per year" card with only a small grey "older estimate" line from 6.4 s to 12.8 s (12:05). **Put a first element at `at` <= 0.5 s in every scene, and never leave more than 5 s without a new beat.**
- **Captions:** 9 orphan cues (one or two words, or under 0.8 s), e.g. "little." for 0.34 s at 9:21, and "on.", "up.", "them.". `assemble.cues_for` splits off sentence tails.
- **Fact-check:** 67 claims, 1 FIX, 4 CHECK. The fact-checker has no shell, so it hand-edited script.json and asked for `prep_script.py` to be run. Its agent file tells it to run prep_script, which it cannot do. The manager ran it.
- **Owner feedback:** the owner gave no change requests at any gate. At the outline gate they answered no option questions, so the defaults were applied. At the script gate they said "do whichever is better", so all 4 suggested wordings went in. Voice preview and final were approved first time. Pattern: this owner delegates choices, so always show a marked recommended default and apply it unless told otherwise.
- **Episode 2 loss (lesson from this session):** Ep02's work/ (voice WAVs, scenes in progress) and its uncommitted scenes.json disappeared when the previous session ended. work/ is gitignored, and scenes.json was only due to be committed at the end of the step. Ep03 did commit the scenes.json draft and new renderer code mid-step (ed2a833), and it worked. **Commit + push scenes.json and any generator script as soon as the first draft exists, again after the layout check passes, and before the full render.** Voice WAVs need no saving: Kokoro is deterministic and regenerates 57 lines in under 3 min.
- **Keep doing:**
  - offer defaults at gates
  - commit scenes.json mid-step
  - hedged wording on uncertain history (Otis quote, Betty Lou Oliver)
  - dense frame sampling of sensitive chapters (62 frames of chapter 6 checked against the owner's "no impact, no falling body" rule)
  - log renderer extensions in improvement-log.md

### Proposals for pipeline-optimizer
1. **Save visuals work mid-step.** Add to the `stickman-visuals` skill and `visual-artist.md`: "commit + push scenes.json and any build_scenes.py after the first draft, after `--check` reaches 0 issues, and before the full render". Evidence: Episode 2 lost its scenes; Ep03's mid-step commit ed2a833 worked. Gain: no lost visuals work (Ep02 lost the whole step).
2. **Subtitle-safe bottom edge.** In `render_scenes.check_scene`, change the bottom limit from `H - 140` (y 940) to about `H - 220` (y 860), and update the skill's "y 40-940" line to match. Evidence: final QA found overlaps in 6 shaft scenes; 74% of cues are two lines; p039 draws down to y 900. Gain: removes an owner-visible defect class, caught at `--check` time.
3. **Empty-screen check.** Add a layout-check warning when a scene's first element starts after 1.0 s, or when more than 5 s pass with no new element appearing. Evidence: 2 s blank at 9:22 (p039, first element at 2.12 s) and a ~6 s near-empty card at 12:05 (p049). Gain: enforces the "new beat every 5-8 s" rule automatically.
4. **Use measured words per minute.** Set `prep_script.py` estimates to ~158 wpm for final length (164 for speech only). Update the 150 wpm figure in the `script-writing` and `channel-style` skills, `scriptwriter.md` and `channel/style-guide.md`. Evidence: 2,279 words gave 834.8 s of speech (163.8 wpm) and a 865 s final; the 15.2 min estimate became 14:25. Gain: episodes hit the length target without padding.
5. **Fact-checker vs prep_script.** `fact-checker.md` says to run `prep_script.py`, but the agent has no Bash. For the manager to decide (permission change, not applied):
   - (a) give fact-checker Bash limited to `python3 pipeline/prep_script.py`; or
   - (b) remove that instruction and have the manager always run prep_script after fact-check and after the script gate.

   Evidence: 02-factcheck.md hand-synced script.json and asked for the rerun. Gain: no stale script.json; no hand edits to generated files.
6. **Name lines in the voice preview.** Add `--lines p001 p006 ...` to `voice_preview.py`. By default, also include every line with a capitalised mid-sentence word (likely a proper name). Update the `voice-qa` skill: "every proper-name line goes in the preview". Evidence: Elisha -> Alicia (p006) passed automatically at 2.9% error; the inspector built the preview by hand. Gain: the owner hears every name; no hand-built preview.
7. **Voice checker normalisation and name flag.** In `check_voice.py`:
   - normalise ordinals, "a hundred and X", "percent", UK/US spellings, and hyphenated/split compounds
   - treat brake/break-type homophones as equal
   - flag (not fail) any proper-noun mismatch in qa.json so the inspector sees it

   Evidence: 13 of 14 non-zero-error lines in Ep03 were normalisation noise or likely Whisper homophones (wear/were and pull/pole are unverified, since Claude cannot hear audio). The one real issue (a name) was hidden among them. Gain: real slips stand out, and short lines with numbers stop failing falsely.
8. **Readiness check command.** Add `pipeline/setup_env.sh --check` (or `pipeline/check_env.py`) that prints the PASS/FAIL list from the `environment-setup` skill. Point `yt-channel-manager.md` and the `episode-pipeline` skill to it ("run this, never ad-hoc imports"). Note: no doc in the repo says `import kokoro`; the manager improvised it. Evidence: an `import kokoro` false alarm caused a needless setup-engineer run. Gain: no false setup runs; a one-command check.
9. **Work during gate waits.** In the `episode-pipeline` skill, say: while waiting at the outline or script gate, run the readiness check, and packaging/trend research if wanted. Recording still waits for approval. Evidence: ~4 h of 5 h 25 min wall clock was gate waiting, and setup ran after script approval. Gain: steps after approval start immediately.
10. **Caption orphans.** In `assemble.cues_for`, merge a tail of 2 words or fewer (or under 0.8 s) into the previous cue. Evidence: 9 orphan cues in Ep03, e.g. "little." for 0.34 s. Gain: cleaner subtitles.
11. **Layout-check false alarms.** Save the first `--check` output as `work/frames/layout-issues-initial.json` (or print counts per issue type) so false-alarm types can be fixed with evidence. Evidence: 164 initial issues, "mostly false alarms" per visual-artist, but the list was overwritten (the final file is empty), so they can't be analysed now. Gain: data to cut triage time in the slowest step.
12. **Reusable scene helpers.** Move the shaft/car/counterweight builders from `episodes/ep03-.../build_scenes.py` into a small shared helper module, or document the file as a template in the `stickman-visuals` skill. Evidence: the 1,127-line generator was written from scratch. Gain: faster visuals on mechanical topics.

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
