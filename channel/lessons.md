# Lessons

Newest first. `retrospective-coach` adds a section after every episode;
`performance-analyst` adds audience lessons. Read before starting an episode.

## Episode 3 - How Water Towers Really Work (There's No Pump Inside) (2026-11-29)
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

## Channel intro + episode structure (owner, 2026-11-29)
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
