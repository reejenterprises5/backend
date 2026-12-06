# Channel context - read this first in every new session

Last updated: 2026-12-05 (by the Channel Manager). Keep this file current; it is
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
- **Voice**: channel default Kokoro `af_heart` 0.85 (`channel/voice/config.json`).
  Owner chose **`am_adam` 0.85** for Ep 4 and Ep 5 (per-episode choice; default not
  changed - ask at the start of each episode, and ask whether Adam should become default).
- **Hook rule**: "You've used/seen X your whole life, but have you ever wondered...?
  Most people think..., but the reality is completely different." (`channel/hook-examples.md`)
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
- 2026-12-06: Ep 6 started in a separate session (title "Ep 6 – new episode"),
  pushing to branch `ep06-work` (branched from this one). Merge its CONTEXT.md
  notes back here when Ep 6 is delivered; keep Ep 5 work on ccr-f50a4521-n0rwct.
