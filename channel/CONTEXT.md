# Channel context - read this first in every new session

Last updated: 2026-12-16 (by the Channel Manager). Keep this file current; it is
the hand-off between sessions (sessions and their scratch files vanish).

## Owner preferences (standing)
- **Never delete anything the owner might need for other videos or other channels.**
  Cleanup removes only bulky work files (work/: voice clips, renders, frames).
  Photos, drawings, scripts, outlines, scene specs and `channel/library/` are kept.
  When in doubt, keep it and ask.
- **4 approval gates are always the owner's**: outline, script, voice_preview,
  final_watch. General messages like "allow everything necessary" are permission to
  keep working on prep/tools, NOT a gate approval. Ask a one-line yes/no.
- **No paid credits, no publishing/uploading/posting** without an explicit OK
  naming the tool and cost.
- **Voice**: channel default **Kokoro `am_adam` 0.85** since 2026-12-06 (owner: "Adam, make
  default"; `channel/voice/config.json`). Previous default af_heart 0.85 (Ep 1-2).
- **End CTA (owner, 2026-12-06)**: every video ends with a short spoken like/comment/subscribe
  line (e.g. "If that surprised you, like, comment, and subscribe for more.") + an animated
  end card (LIKE / COMMENT / SUBSCRIBE buttons). Budget ~10 extra words.
- **New look (owner, 2026-12-06, from reference Short youtube.com/shorts/2e4q9UJfJt0, "Asia Maps & Tales")**:
  real satellite/map imagery as the full-bleed background (we use NASA public-domain imagery,
  NOT Google Earth), with flat cartoon characters (stickmen upgraded: coloured clothes/hats,
  simple faces), map pins + dashed travel lines, bold white centred captions mid-screen.
  First used for Ep 6.
- **Hook rule (owner, 2026-12-14: "Myth-first default")**: open on the myth with the topic noun
  in second 1, then flip it: "Wear a hat. Your head loses half your body heat. Right? Wrong.
  It's about a tenth." (Ep 10). ~15-20 words, <=12 s on screen. The old "You've ... your whole
  life, but have you ever wondered...?" pattern (Ep 2-9) is retired. See `channel/hook-examples.md`.
- **Shorts pauses (owner, 2026-12-14: "Yes, 0.7 s default")**: 0.7 s between lines, 1.5 s
  before the end card (Ep 10 voice gate: "Make the pauses shorter").
- **Visual identity**: off-white #F7F4EC, ink #222222, one orange #FF7A1A accent.
  From Ep 5 the owner wants MORE than stickmen: motion graphics, airflow/particles,
  camera moves and real photos - **free/local only** (own renderer + public-domain photos).
- Owner is often away from the phone: do all prep that does not need a gate, save
  it, then wait at the gate with a short "what to decide" message.

## Where things are
- `pipeline/` tools; `pipeline/stickman.py` + `render_scenes.py` = renderer.
  New (Ep 5): `move`, `rotate`, `airfoil`, `flow` (airflow streamlines with
  moving dots, orange highlight, downwash), per-scene `camera` zoom/pan,
  `image` with `fit: cover`, `kenburns`, `frame`, `tint`, `credit`,
  `force_arrow`, `counter`, `plate` (text backing on photos). Reference:
  `.claude/skills/stickman-visuals/SKILL.md`. Old scenes render identically.
- `channel/library/` = **shared reusable assets** (survive any episode cleanup):
  - `photos/` public-domain NASA photos + `CREDITS.md` (b757.jpg - crop the
    bottom NASA caption bar, y < 1520; vortex.jpg red smoke wake vortex;
    f16xl_smoke.jpg wind-tunnel smoke test). Credit "Photo: NASA".
  - `drawings/plane.png` side-view plane silhouette (for `move`/`rotate`).
  - `scene-templates/` working scenes.json examples of every new feature
    (+ preview PNG). Paths are repo-relative; run from repo root.
- Downloading photos: Wikimedia `upload.wikimedia.org` works with a descriptive
  User-Agent; use standard thumbnail widths (1920px works, 2400px returns 400);
  429 = rate limit, wait and retry. `www.grc.nasa.gov` and cam.ac.uk are NOT on
  the network allow-list (fact-checker used search excerpts).
- Lessons per episode: `channel/lessons.md`; improvements: `channel/improvement-log.md`;
  ideas backlog: `channel/ideas.md`.

## Episode status
| Ep | Folder | Status |
|---|---|---|
| 2 | ep02-how-batteries-work | delivered |
| 3 | ep03-beyond-dimensions-... | abandoned draft (outline approval was misrecorded); keep |
| 4 | ep04-how-gps-knows-where-you-are-vertical-short | delivered, approved (Adam, 49.2 s); cleaned 2026-12-05 by another session (old rules) - outline/script/scenes restored, work/ gone |
| 5 | ep05-how-airplanes-really-stay-up-vertical-short | **assembled, final check passed; waiting for owner final_watch** (49.4 s, -14.0 LUFS) |
| 6 | ep06-winter-isn-t-distance-why-we-have-seasons-vertical | **delivered + posted 2026-12-06** (57.5 s); retrospective done; cleaned (work/ removed, reusable kept) (branch ep06-work) |
| 7 | ep07-how-your-phone-knows-which-way-is-up-vertical-shor | **delivered + owner POSTED it (by 2026-12-08); owner: "didn't do as well as last one" (Ep 6); retrospective done; pipeline-optimizer running, cleanup after** (vertical Short ~50 s, am_adam 0.85, map+cartoon look, CTA end card); branch `ep07-work` |
| 8 | ep08-frost-isn-t-because-the-air-is-freezing-vertical-s | **outline + script approved; voice generated (7/7 QA pass), full preview 48.6 s sent; voice approved; visuals rendered, assembled 48.5 s, -14.0 LUFS, final check PASS 13/13; owner approved final ("Approve as is"); delivered (not posted by Claude); retrospective done; cleaned (work/ removed; work/make_scenes.py lost - see lessons)** (vertical Short ~48 s, 113 words, am_adam 0.85, map + cartoon look); branch `ep08-work` |
| 9 | ep09-the-shortest-day-isn-t-the-earliest-sunset-vertica | **outline approved ("London"); script approved ("Approve + both tweaks": "around December eighth", NYC-labelled sunrise caption), 113 words; voice generated, QA 7/7, full preview 51.0 s sent; voice approved ("If it's Adams voice then approved" - verified am_adam 0.85; owner had not listened yet); visuals rendered (clock renderer type, NASA world maps to library); assembled 51.0 s, -14.0 LUFS; final check PASS (subs 388 px above bottom); owner approved final ("Approve as is"); delivered (not posted by Claude); retrospective done (13 proposals in lessons.md); cleaned 2026-12-09 (61.7 MB media removed; generators, JSON, preview.mp3 kept). POST BEFORE 21 Dec (best by ~15 Dec)** (vertical Short ~48-50 s, <=115 words incl. CTA, am_adam 0.85, map + cartoon look; post by ~15 Dec, before the 21 Dec solstice); branch `ep09-work` |
| 10 | ep10-your-head-doesn-t-lose-most-of-your-heat-vertical- | **outline, script (+ (adults) caption), voice (v2, pauses 0.7 s) approved; visuals rendered; assembled 42.2 s, -14.0 LUFS; final check PASS; owner approved final ("Approve as is"); delivered (not posted by Claude). retrospective done (10 proposals); cleaned (123.8 MB freed); packaging when asked** (vertical Short, 110 words, am_adam 0.85, map + cartoon look, myth-first hook Ep 10 only); branch `ep10-work` |
| 11 | ep11-your-breath-isn-t-steam-vertical-short | **outline, script (+ caption HOW CLOUDS FORM), voice approved; assembled 43.9 s, -14.0 LUFS; final check PASS 14/14; owner approved final ("Approve as is (Recommended)"); delivered (not posted by Claude); retrospective done (6 proposals); cleaned (96.7 MB freed); packaging when asked** (vertical Short, 114 words, am_adam 0.85, map + cartoon, myth-first hook, 0.7 s pauses); owner deadline 10:45 PM Eastern 2026-12-14; branch `ep11-work` |
| 12 | ep12-poinsettias-aren-t-poisonous-vertical-short | **outline, script (P5 'only ever hearsay'), voice (46.1 s, QA 7/7) approved; assembled 46.1 s, -14.0 LUFS; final check PASS 14/14; owner approved final ("Approve as is (Recommended)"); delivered (not posted by Claude; post before 25 Dec); retrospective done (5 proposals); cleaned (86.0 MB freed; map crops rebuild via make_scenes.py); packaging when asked** (vertical Short, 109 words, am_adam 0.85, map + cartoon); branch `ep11-work` (only push branch this session) |
| 13 | ep13-your-car-doesn-t-need-to-warm-up-vertical-short | **outline, script (fact-check: 'could make ... stall'), voice (47.5 s; p004/p005 hand-accepted) approved; assembled 47.5 s, -14.0 LUFS; final check PASS 14/14 (2 advisories); owner approved final ("Approve as is (Recommended)"); delivered (not posted by Claude); retrospective done (6 proposals); metadata.md written (owner: "Metadata"); cleaned (109.6 MB freed)** (vertical Short, 111 words, am_adam 0.85, map + cartoon, myth-first hook); branch `ep13-work` |
| 14 | ep14-sugar-doesn-t-make-kids-hyper | **outline, script (+2 tweaks; 'sixteen papers'), voice (45.0 s, 7/7) approved; assembled 45.0 s, -14.0 LUFS; final check PASS 14/14; owner approved final ("Approve as is (Recommended)"); delivered (not posted by Claude; post before New Year); retrospective done (6 proposals); metadata.md written (owner: "Meta data"); cleaned (52.8 MB freed)** (vertical Short, 108 words, am_adam 0.85, map + cartoon, myth-first hook); branch `ep13-work` |

### Ep 5 details (vertical Short, "How airplanes really stay up")
- Owner confirmed topic, voice am_adam 0.85, free/local visuals.
- Done: outline (recommended title "Planes Don't Fly the Way You Were Taught"),
  pre-draft script (124 words, ~54 s, marked PRE-DRAFT), fact-check (20 claims,
  0 errors, CHECK: hook "Most" vs "Many people think"), 3 NASA photos, renderer upgrade.
- Gates approved: outline + script ("Approved everything"; hook keeps "Most people
  think"), voice_preview ("Yes"; am_adam 0.85, 7/7 lines 0% error, 39.0 s speech).
- Voice raw loudness -18.4 LUFS -> must normalise to ~-14 at assembly.
- `voice_preview.py` bug: skips p003 on 7-line scripts (paras[:2]+paras[len//2:]);
  full preview was built with ffmpeg concat instead. Fix later (pipeline-optimizer).
- Now: visual-artist writing scenes.json with new features + library photos and
  rendering via heavy.sh. Next: manager views sample frames -> video-assembler
  (vertical, loudness ~-14) -> final-qa-inspector -> owner final_watch ->
  delivery-manager -> retrospective -> cleanup (keeps reusable material).
- 2026-12-05 17:40: visuals rendered (0 layout issues), assemble.py fixed (two-pass
  loudnorm; vertical subs MarginV 27, sentence-based 34-char lines), final/episode.mp4
  sent to owner. Waiting for final_watch. Then delivery-manager -> retrospective ->
  pipeline-optimizer (voice_preview.py p003 bug; SUB_BOX vertical zone) -> cleanup.

### Ep 6 details (vertical Short; branch `ep06-work`)
- 2026-12-06: owner chose vertical Short, voice am_adam 0.85 (and made Adam the channel
  default), free/local visuals as Ep 5. Topic: owner said "Let's research first" ->
  trend-scout refreshing `channel/ideas.md`; then ask the owner to pick the topic.
- 2026-12-06: ideas.md refreshed (vidIQ unavailable, estimates). Top 5: seasons/winter
  (recommended), microwave, metal vs wood, fridge, sky blue.
- Owner picked **"Winter isn't distance" (seasons)**. Owner clarified "Yh I'm done with it" =
  "Yes, approve Ep 5" -> relayed to the Ep 5 session (unarchived it; it records final_watch).
  This session did not touch ep05.
- Note: other sessions are running Ep 7 (phone which way is up) and Ep 8 (bank card) on another branch.
- Next: new_episode.py -> idea-strategist outline -> owner `outline` gate.
- Script approved ("Approve, Many people"), 130 words incl. subscribe line. Owner wants Ep 6 in the
  new map + cartoon look (see Owner preferences).
- Voice approved ("Yes, approve voice"), 48.2 s preview, raw -18.5 LUFS (assemble normalises to -14).
- Visuals rendered (5 NASA photos to library, renderer: cartoon_person/sun/pin/snow/button/icon; templates end-cta.json, map-cartoon-demo.json). Assembled 57.5 s, -14.0 LUFS; final check PASS. Waiting for owner final_watch -> delivery -> retrospective -> cleanup.
- Ep 7 continues in a separate session ("Ep 7 – phone knows which way is up (new look)", branch ep07-work, started from ep06-work). Older Ep 7/Ep 8 sessions on another branch lack the new rules.

### Ep 7 details (vertical Short, "How your phone knows which way is up"; branch `ep07-work`)
- 2026-12-06: owner picked topic in the Ep 6 session; new rules: <=115 words incl. CTA (Ep 6 lesson: 130 words -> 57.5 s), hook "Many people think", am_adam 0.85, map + cartoon look, end-cta card.
- An older session made a 10-min long-form Ep 7 on the same topic on branch `ccr-bbd0266f-6gkcb0` (af_heart, old rules; delivered there). This session replaces it as the Ep 7 Short; its script was used only for myth/twist ideas.
- Next: idea-strategist outline -> owner `outline` gate.
- 2026-12-08: owner uploaded Ep 7; it is doing worse than Ep 6 (owner's words, no numbers yet). performance-analyst should compare Ep 6 vs Ep 7 once 48 h of data exist (free tools only).
- Ep 8 started in a SEPARATE session (owner request 2026-12-08) on branch `ep08-work`, based on `ep07-work`. Note: the old branch `ccr-bbd0266f-6gkcb0` also has an unrelated "ep08" (bank card) - different branch, old rules.

### Ep 8 details (vertical Short, "Frost Isn't Because the Air Is Freezing"; branch `ep08-work`)
- 2026-12-08: Ep 6 vs Ep 7 analysis (channel/analytics/2026-12-08-ep06-vs-ep07.md): no free numbers (vidIQ has no channel connected; per-video reads cost 5 credits, none spent). Hypotheses: topic pull, topic noun in first 3 s, jargon-free middle. Owner can paste YouTube Studio numbers ~2026-12-10.
- ideas.md refreshed (winter/everyday myths). Owner picked **Frost** (recommended) and confirmed standard format (Short ~50 s, <=115 words incl. CTA, am_adam 0.85, map + cartoon).
- Outline: 113 words, 7 beats, predicted 48.0 s. Next: owner `outline` gate -> scriptwriter -> fact-checker -> `script` gate.
- ep07-work has later pipeline commits (5ebd934 tested?; fb39d94/e311319/a0b3696 WIP, untested per the Ep 7 manager). Not merged yet; check tools before relying on them.

### Ep 9 details (vertical Short, "The Shortest Day Isn't the Earliest Sunset"; branch `ep09-work`)
- 2026-12-09: started in a separate session from ep08-work (86d1a85) at the owner's request. Note: an old-rules lineage (branch ep09-noise-cancelling-outline, from ccr-bbd0266f-6gkcb0) has its own "Ep9" noise-cancelling outline - ignored; noise-cancelling stays parked.
- trend-scout refreshed ideas.md (frost removed; free web estimates, no vidIQ credits). Owner picked **Shortest day** (recommended) and confirmed the usual format (Short ~48-50 s, <=115 words incl. CTA, am_adam 0.85, map + cartoon). Timing: post by ~15 Dec.
- Owner said "Yes, test + fix" to pipeline work: pipeline-optimizer is testing/merging the ep07-work tool commits (fb39d94/5ebd934/e311319 common.py/a0b3696), raising vertical subtitles ~200 px, and fixing cleanup.py to keep small *.py/*.json/*.md files. Do NOT run Ep 9 cleanup until the cleanup.py fix is merged.
- Next: idea-strategist outline -> owner `outline` gate.
- Outline approved: owner replied "London" (approve + on-screen London pins 3:51 pm 12 Dec / 8:06 am 30 Dec; no extra words). pipeline-optimizer finished all 4 fixes (merged ep07 tools, subs +230 px with final_check rule, cleanup keeps text/code files, approval notes). Ep 9 state vertical=true.

### Ep 10 details (vertical Short, "Your Head Doesn't Lose Most of Your Heat"; branch `ep10-work`)
- 2026-12-10: started in a separate session from ep09-work (673cacd) at the owner's request.
- Owner: "Let's change the starting hook today" -> picked **Myth first** ("X, right? Wrong. ..."; topic noun in second 1). **Ep 10 only**; the old "You've ... your whole life" hook stays the channel default (hook-examples.md unchanged).
- trend-scout refreshed ideas.md (shortest day done; free web estimates, no vidIQ credits). Owner picked **Head heat** (recommended); format confirmed (Short ~48-50 s, am_adam 0.85, map + cartoon).
- Ep 9 open decisions answered: (a) sans-serif map-pin labels = YES; (b) phone preview link = not chosen (final watch stays first listen unless owner asks); (c) fact-check allow-list = not chosen (no environment change). Ep 9 tool proposals: "Yes, test + fix" -> pipeline-optimizer running (also does the sans-serif pin labels).
- No Studio numbers for Ep 6-9 pasted yet.
- Next: idea-strategist outline -> owner `outline` gate.
- Delivered 2026-12-10: final/episode.mp4 42.2 s. Tool fixes 1-4, 7-9 merged (5 final_check sampling, 6 am_adam pre-gain pending). Commons helper can't download until thumb.wikimedia.org is allowed (owner decision).
- 2026-12-14 owner decisions: myth-first hook = channel default; 0.7 s Shorts pauses = default; Ep 10 tool fixes "Yes, test + fix" (pipeline-optimizer); network allow-list change (thumb.wikimedia.org, www.bmj.com, www.livescience.com) was proposed and DENIED in the approval prompt - do not re-propose; Commons helper stays queue-only, fact-check uses search excerpts.
- 2026-12-14: Ep 11 started in a separate session ("Ep 11 – new Short (myth-first hook)", branch ep11-work, from ep10-work 731dfe2) at the owner's request. Ep 10 tool fixes still landing here on ep10-work; Ep 11 merges them when done.


### Ep 11 details (vertical Short, "Your Breath Isn't Steam"; branch `ep11-work`)
- 2026-12-14: started in a separate session from ep10-work at the owner's request. Owner: "I want it done by 10:45 allow everything" -> clarified 10:45 PM tonight (Eastern). "Allow everything" = keep working, not a gate approval.
- trend-scout recommended Poinsettias (holiday window); owner picked **Breath Isn't Steam** (offered from the earlier ranking to save time).
- Gates: outline "Approve (Recommended)"; script "Approve + caption fix (Recommended)" (P5 caption HOW CLOUDS FORM; fact-check dropped "exactly" in P5 and the scriptwriter cut "Together," from P4 = 114 words); voice "Approve voice (Recommended)".
- Ep 10 optimizer fixes had not landed on origin/ep10-work by 17:19 UTC; visuals run on the committed pipeline (no mid-render tool changes).
- 2026-12-14 18:03 UTC: parent session resumed the stalled Ep 10 optimizer; fixes will land on origin/ep10-work. **Ep 12: merge origin/ep10-work before starting.**

### Ep 12 details (vertical Short, "Poinsettias Aren't Poisonous"; branch `ep11-work`)
- 2026-12-15: owner "Let's start episode 12"; picked "Poinsettias (Recommended)" from ideas.md (no trend-scout rerun). Ep 10 fixes still not on origin/ep10-work; defaults by hand.
- Gates: outline "Approve (Recommended)"; script "Approve (Recommended)" (fact-check: doctor's hearsay admission unconfirmed -> P5 "It was only ever hearsay.", 115 -> 109 words; no Mexico pin); voice "Approve voice (Recommended)"; final "Approve as is (Recommended)" (known: subtitle splits "nineteen nineteen" at ~0:11).
- End-card credit moved top-right (fixes the Ep 11 advisory for this episode only; the end-cta template is unchanged).

### Ep 13 details (vertical Short, "Your Car Doesn't Need to Warm Up")
- 2026-12-16: owner "Start new one" -> picked "Car warm-up (Recommended)"; folder + state created on ep11-work (224bda2). Owner then: "Do it in a different session" -> handed to a new session (branch `ep13-work`); this session stopped its outline draft (no file written).
- 2026-12-16 (ep13-work session): origin/ep10-work had no new pipeline commits (db174ac already merged) -> owner defaults by hand.
- Gates: outline "Approve (Recommended)"; script "Approve (Recommended)" (fact-check 26 claims, 1 FIX P5 "made" -> "could make"; excerpt-only verdicts; "most carmakers say" = DOE wording); voice "Approve voice (Recommended)" (full preview 47.5 s; Whisper heard "car makers" and "cold engine stall" - hand-accepted; sibilant at 6.08 s in p005).
- Visuals: 7 scenes, render 5 min 46 s; new library drawings/car-cartoon.png, car-cartoon-engine.png, car-old-boxy.png, scene-templates/split-compare.json. End card credit top-right.
- Final: 47.5 s, -14.0 LUFS, PASS 14/14; advisories (2.3 s still at 0:26; subtitle split 'wait about / thirty seconds'). Owner: "Approve as is (Recommended)". Packaging final/metadata.md (owner asked "Metadata"; recommended title "Your Car Doesn't Need to Warm Up"). Retrospective in lessons.md; cleaned. Not posted by Claude.

### Ep 14 details (vertical Short, "Sugar Doesn't Make Kids Hyper"; branch `ep13-work`)
- 2026-12-17: owner "Start new video in a different session"; a new session could not be created (session depth limit 8), owner: "Idk do something" -> run in the Ep 13 session on ep13-work (only push branch). Hand-off brief kept at channel/handoff-ep14.md. Topic: "Sugar & hyper kids (Recommended)". Ep 10 tool fixes still not on origin/ep10-work - defaults by hand.
- Gates: outline "Approve (Recommended)"; script "Approve + both tweaks (Recommended)"; voice "Approve voice (Recommended)"; final "Approve as is (Recommended)". New library: cupcake (+base/frosting), kids-party, mom-and-son (+mom, son), scene-templates/blind-test.json. Render 23 min (slow: many wobble animations + background zoom). Flipped cartoon kids lose arms (stickman.py flip bug, see lessons).
- Next episode: this session hit the session depth limit; the owner should start a fresh session (from the latest ep13-work) for Ep 15.

### Ep 15 (to start in a new session)
- 2026-12-17: owner: "Next episode in different session with the topic why are we alone in the universe or are we alone in the universe?" This session cannot create sessions (depth limit) -> brief in channel/handoff-ep15.md; owner starts a new session from ep13-work (branch ep15-work).
