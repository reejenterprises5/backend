# HOSHINO Episode 1 - script summary

- **Total runtime (sum of shot lengths):** 363.1 s = **6:03**
- **Shots:** 74 (scene timings: 1 = 40.0 s, 2 = 60.0 s, 3 = 60.0 s, 4 = 70.0 s, 5 = 60.1 s, 6 = 51.5 s, 7 = 21.5 s; all within +-10% of the outline)
- **Backgrounds:** 8 (rooftop_night, moon_sky, street_sakura_morning, classroom_day, rooftop_day, city_dusk_street, apartment_hall_dusk, mio_room_night); rooftop_night and moon_sky can reuse the backflip asset's bg_rooftop.png and bg_moon.png
- **Distinct new full-body poses:** 13 (akari 6, mio 2, ren 3, lantern 1, yui 1) + the reused backflip drawings
- **Close-up portraits:** 3 portrait ids - akari_cu_front (8 expressions), mio_cu_front (3), ren_cu_front (3) = 14 expression portraits, each with mouth-open / mouth-closed / eyes-closed variants (42 drawings); plus 1 hairpin insert and 2 photo props. Lantern is faceless (speech shown as light pulses), no portrait.
- **Backflip:** shots 5.12-5.13 (about 4:41-4:50), end of Scene 5, when Akari reaches the night rooftop; REUSE: akari-backflip-detailed (9.1 s, split at the cut to the smirk close-up)

## Spoken words per character (606 total)
| Character | Voice | Words |
|---|---|---|
| AKARI | af_heart | 325 (5 of them already recorded in the backflip asset) |
| REN | am_adam | 102 |
| LANTERN | am_onyx | 96 |
| MIO | af_bella | 60 |
| TEACHER | am_adam (off screen) | 23 |

## Choices
- **Cold open is a flash-forward to Scene 6** and reuses the existing Akari sample (images s1-s3 and the same lines); Lantern's first line is said twice (1.6 and 6.2) so the episode visibly "catches up" to its opening - one recording, two camera angles.
- **Backflip as bravado:** Akari storms onto the rooftop shouting at whatever took Ren, does the flip ("Watch this." / "Hmph. Too easy.") to prove she is not scared - matching her "loud outside, terrified inside" personality - and the hairpin flares and Lantern appears straight after, deflating her (6.3).
- **Cliffhanger sharpened:** Mio's line is "Akari? Why do I know that name?" instead of a bare "...Akari?" - avoids a one-word TTS line and makes it clear Akari herself is now being forgotten, paying off "Tonight, I think I'm next" from the cold open (and 5.5 "So can I").
- **Production economy:** 8 backgrounds with two of them carrying 42 of 74 shots (classroom_day, rooftop_night); the teacher is voice-only; classmates and the city crowd are soft silhouettes; the "forgetting" is shown with cheap inserts (blank sign, poster, nameplate, roster, blurred photos) and colour-draining grades instead of new locations.
- **Room to breathe:** 606 spoken words over 6:03 (~100 wpm) leaves silent beats for action and reactions (Ren's vanishing 4.6-4.7, rooftop silence 3.6, the bread drop 3.9). One small addition to the outline: Lantern deflects Akari's question about Yui ("a question for another night") as a hook for later episodes.

## Notes for checking
- "Watch this." is a two-word line, but it is already recorded inside the reused asset, so no new TTS take is needed.
- Ren's line in 4.5 should be cut off mid-word in the edit (the full sentence is recorded, then trimmed).
- `pipeline/prep_script.py` was not run: it parses the narration format (paragraph + Visual:) and would write a misleading script.json for this screenplay. Digits, short lines and 2-lines-per-shot were checked with a separate parse instead (no digits; the only short line is the prerecorded "Watch this.").
