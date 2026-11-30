# Lessons

Newest first. `retrospective-coach` adds a section after every episode;
`performance-analyst` adds audience lessons. Read before starting an episode.

## Host character (owner, 2026-11-28)
- From Episode 3 every video is explained by **Ada**, a nerdy stick woman (`host`
  element), with an intro after the hook and an outro asking viewers to subscribe.
  Episodes 1-2 stay as they are. Rules: `channel/character.md`.

## Channel intro + episode structure (owner, 2026-11-29)
_From branch `claude/water-tower-pressure-video-2gxmod` (6010316). **Open question for the manager/owner:** this structure (questions teaser + "Behind the Walls" sting, outro asks like/comment/subscribe) and the host rule above (hook -> Ada's intro line; outro = payoff + Ada's subscribe line) were saved by parallel sessions on 2026-11-29 and were never reconciled. `channel/hook-examples.md` currently follows the host rule. Ask the owner how they combine (e.g. hook -> Ada intro line -> questions teaser -> sting) before the next outline. The sting script (`channel/intro-sting/`) was not merged: it needs renderer elements from that branch._
- Channel name: **Behind the Walls**.
- From Episode 3 on: cold-open hook -> "In this video we're going to answer N questions" (list 4-5 intriguing questions) -> ~5 s branded intro sting (stickman, "?" -> orange spark -> lightbulb, "Behind the Walls" writes on, tagline "Follow the spark.") -> one chapter per question in order -> outro asking to like, comment the next topic, and subscribe.
- This replaces "no channel intro" in hook-examples.md. Hook may run ~18 s with the questions teaser.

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

## Episode 3 (water-tower session) - How Water Towers Really Work (There's No Pump Inside) (2026-11-29)
_Merged 2026-11-30 from branch `claude/water-tower-pressure-video-2gxmod` (commit d97fdc8). That session's "Episode 3" was the water-tower video; this branch's ep03 is undersea cables. Its code changes (Drip `drop` element, write-on text, dashed paths, `from:` moves, `channel/intro-sting/`, `display_text` captions, av pin) were NOT merged here - see improvement-log._
- Time: about 2.5 h of production from topic to final (03:50-07:08 UTC, including owner gate waits). The guide expects about 3.5-5 h, so this run was faster. Gate waits were outline 9 min, script 41 min, voice preview 76 min, and final watch about 14 h (approved at 21:12). Step times: setup 1 min, idea/outline 3 min, script 4 min + fact-check 3 min (guide 20), voice 2m45s (guide ~60), voice QA 3m24s (guide 15), visuals 43 min (guide 60-120; render 24 min), assembly 2 x 3.5 min (guide 20), final QA 2 min (guide 5). Slowest step: visuals, because the first layout check found 38 issues in 18 scenes, four new element types had to be built (Drip drop character, write-on text, dash, slide-in), and the reusable intro sting was built (`channel/intro-sting/`). One more re-render followed (p038, the Q3 battery twist).
- Voice: 0/55 lines retaken; 837 s of narration; final runtime 869.7 s (14.5 min, target 15). The only failure was p017, with a word error of 18%. Whisper heard it word for word, but `check_voice` compared "P S I" in the script with "PSI" as heard, and "a hundred" with "100". It was accepted by hand. Only one line was under 8 words (p009, 6 words) and it passed. Writing short lines as "Number one. ..." worked well.
- Spelled-out acronyms cause trouble twice: the TTS needs "P S I", but the checker and the burned captions need "psi". Assembly had to be re-run because the captions showed "P S I". It is now fixed with `display_text` in `assemble.py`.
- Visuals: the first check found 38 layout issues in 18 scenes. All were fixed and `layout-issues.json` ended empty. Final QA passed with three optional polish items, which the owner skipped: (a) brief one- or two-word caption cues. QA flagged 4, and the SRT actually has 6 cues under 1.0 s: "shower?" 0.30 s, "rooftops?" 0.39 s, "below it." 0.71 s, "from below." 0.72 s, "sixty-five psi." 0.81 s, "giant ice cube?" 0.96 s. These come from question or sentence ends split onto their own cue. (b) In p012, the 'riser' label touches a tower leg. (c) A near-empty frame of about 5 s at the start of Q5 (p046), where nothing draws until the NYC rooftops appear.
- Assembly: `assemble.py` makes the "Behind the Walls" sting into its own chapter of under 10 s on every run. It had to be removed from `chapters.txt` by hand twice and folded into "Five questions". Final chapters: 8, the shortest 37 s.
- Voice preview: the default `voice_preview.py` clip did not include the intro sting, so the preview with the sting was built by hand before the owner gate.
- Setup: `av` had to be pinned to <17 (now in `setup_env.sh`).
- Fact-check: 38 claims, 1 FIX (p036 "soaks up jolts" changed to "smooths out swings"), 3 CHECK items for the owner. The fact-checker had no shell, so it edited `script.json` by hand and asked for `prep_script` to be re-run.
- Script vs. rules: the scriptwriter found that the owner's new structure conflicts with the hook skill ("no channel intro") and the script-writing rule "soft call to action" (`script-writing/SKILL.md` line 39). The owner's new outro asks viewers to like, comment the next topic, and subscribe.
- Owner feedback: channel name "Behind the Walls". New structure from ep03 on (see the section below). Script approved as written ("nothing moves" hook kept). Voice approved first time. Final: "video good", uploaded without the polish fixes.
- Keep doing: a recurring character (Drip) carried through all five questions; "N questions" chapters that match the teaser one to one; feet/psi spoken with metric on screen; reusing `channel/intro-sting/` without changes; reviewing extra frames at key moments (sting, Q3 twist, outro) as well as the contact sheet.
- Next time: when a scene starts a new chapter, draw the first element within 1 s (avoids the Q5 empty-frame issue). Place labels such as 'riser' with a gap from the drawing they point at.
### Proposals for pipeline-optimizer
1. `assemble.py`: fold any chapter under 10 s (e.g. the intro sting) into the next chapter automatically, instead of only warning. Evidence: "Behind the Walls" removed by hand twice in ep03. Expected gain: no hand edits, and no risk of losing YouTube chapter markers.
2. Caption builder in `assemble.py`: merge cues under 1.0 s, or of 1-2 words, into the previous cue (or the next one if they open a sentence), keeping cues under the max line length. Evidence: 6 cues in ep03 between 0.30 and 0.96 s. Expected gain: removes a final-QA polish item every episode.
3. `check_voice.py` `norm()`: collapse spelled acronyms ("P S I" to "psi"; any run of single letters), map "a hundred/a thousand" to "one hundred/one thousand" before digit conversion, and make the comparison case-insensitive. Evidence: p017 false fail (18% word error on a perfect read). Expected gain: no manual accepts, and voice QA stays automatic.
4. Add `display_text` to `prep_script.py`, set at the source (spoken "P S I" shown as "psi"), so captions, `check_voice` and the scene SAYS text all use it. Evidence: assembly re-run because of "P S I" captions. Expected gain: one assembly run instead of two (about 3.5 min) and one less QA cycle.
5. `voice_preview.py`: when `channel/intro-sting/` exists, add the sting at the hook -> questions point by default (flag `--no-sting`). Evidence: the ep03 preview was built by hand. Expected gain: a preview that matches the real opening, with no hand work.
6. Update the skills to the owner's new structure: `idea-outline` (hook -> "N questions" -> sting -> one chapter per question -> outro), `script-writing` (replace "soft call to action" with the like / comment-next-topic / subscribe outro; allow a hook of about 18 s), and `channel/hook-examples.md` (remove "no channel intro"). Evidence: the scriptwriter flagged the conflicts. Expected gain: no rule conflicts or rework at the script gate.
7. `stickman-visuals` skill / layout check: (a) flag any scene whose first 1.5 s has no drawn element (catches the p046 empty frame); (b) require a minimum gap of about 12 px between a label and the shape it names (p012 'riser'). Also list the new elements (Drip, write-on text, dash, slide-in) in the skill so they are reused. Evidence: 38 first-pass layout issues; 2 polish notes. Expected gain: fewer first-pass layout issues and a shorter visuals step.
8. Fact-checker agent: give it Bash for `prep_script.py` only (or have the manager re-run it automatically after a FIX). Evidence: `script.json` was edited by hand in ep03. Expected gain: no drift between `script.md` and `script.json`.

## Episode 3 (elevator session) - The Terrifying Reality: Why Elevators Can't Plummet (2026-11-28)
_Merged 2026-11-30 from branch `ccr-a21c80c9-mho9h0` (commit 0178e9c). That session's "Episode 3" was the elevator video. Its pipeline changes from these proposals (commit 95d90ae: check_env.py, check_voice normalisation, voice_preview name lines, caption orphan merge, empty-screen warnings, y 860 limit, first layout check kept) were NOT merged here; only doc-only rules were - see improvement-log._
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
