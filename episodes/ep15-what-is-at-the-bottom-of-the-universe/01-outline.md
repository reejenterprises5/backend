# Outline: What is at the bottom of the universe? (Short, ~50-55 s)

## Short setup (owner to confirm)
- Reference look: official `short_vertical` style from `channel/style-guide.md` (same as Ep13/Ep14): darkened NASA public-domain photo backgrounds with an "Image: NASA" credit pill, flat cartoon drawings with thick #222 outlines, big white outlined headlines, dark #222 subtitles with a light outline, like/comment/subscribe end card.  <- CONFIRM, or send a reference video
- Voice: ElevenLabs "Adam - Dominant, Firm" (`eleven_v4`), Shorts default since 2026-12-19. About 1 credit per character, so about 750-900 credits for this script (Ep14: 143 words = 828 credits). Fallback: Kokoro `am_adam` 0.85 (free).  <- CONFIRM
- CTA line: yes. The last line is "If that surprised you, like, comment, and subscribe for more."
- Length: about 50-55 s. 8 lines, about 133 words (target 125-135 for ElevenLabs Adam at about 154 wpm; Ep14 ran 143 words = 59 s, so this draft keeps under 135).
- Angle (owner's choice): "Is there a bottom?" Space has no up or down, no floor and no edge. NOT the smallest-scale (atoms/quarks) angle.

## Title options
1. **What Is at the Bottom of the Universe?** (38 chars). Recommended: it is the owner's topic word for word, it is a question people really search, and the answer ("there isn't one") is the surprise.
2. **Does Space Have a Bottom?** (25 chars). Shorter and punchier for the Shorts feed, but a little less searchable.
3. **What If You Kept Falling Down Forever?** (38 chars). A "what if" angle, good as a thumbnail/overlay line.

(vidIQ `vidiq_score_title` was not available in this session, so the titles are not scored.)

## Hook (first ~12 s, 1-line Shorts form of the owner's rule)
> "You've fallen down your whole life, but have you ever wondered what's at the bottom of the universe? Most think space has an up and down, but the reality is completely different."

- Familiar: falling down (everyone has done it).
- Question: what's at the bottom of the universe? (a real 14-year-old question)
- Myth to disprove: "space has an up and a down". Lines 2-5 disprove it, and the payoff answers it.

## The one thing we follow
**An orange "DOWN" arrow (#FF7A1A, the spark).** It starts under the beanie kid's feet pointing at the ground. On Earth it points at the planet's centre, so two arrows on opposite sides of Earth point opposite ways. On the space station it still points at Earth while the kid slides sideways past it. Out between the galaxies it shrinks and spins slowly with nothing to point at. Near the end it turns into a radius line ("how far we can see"), and at the payoff it points down at Earth again: "down" is only wherever gravity pulls you.

## Twist (~33-38 s, about 60-70% in)
There is no floor and no wall waiting. As far as we know, the universe has **no edge and no centre**. The only "edge" is how far we can see.

## Payoff (answers the hook)
> "So there's no bottom. Down is just wherever gravity pulls you."

## Beats (one scene per line; times estimated at ~154 wpm plus short pauses)
Numbers are written as words. Word counts are for the spoken text only.

| # | Time (s) | Spoken text (draft wording for the scriptwriter) | Words |
|---|----------|--------------------------------------------------|-------|
| 1 | 0.0-13.0 | You've fallen down your whole life, but have you ever wondered what's at the bottom of the universe? Most think space has an up and down, but the reality is completely different. | 32 |
| 2 | 13.0-19.8 | On Earth, down means toward the planet's center, so across the world, it points the opposite way. | 17 |
| 3 | 19.8-27.2 | On the space station, astronauts float. They're still falling, but moving sideways so fast they keep missing Earth. | 18 |
| 4 | 27.2-33.0 | Fly out between galaxies, and gravity gets so weak that down barely means anything. | 14 |
| 5 | 33.0-38.5 | (TWIST) As far as we know, the universe has no edge and no center. | 13 |
| 6 | 38.5-45.9 | The only edge is how far we can see, about forty-six billion light-years. Past that? Probably more universe. | 18 |
| 7 | 45.9-50.6 | (PAYOFF) So there's no bottom. Down is just wherever gravity pulls you. | 11 |
| 8 | 50.6-54.8 | If that surprised you, like, comment, and subscribe for more. | 10 |
| | **~55 s** | **Total** | **133** |

Word budget per beat: hook about 30, then 13-18 per beat, payoff about 11, CTA 10. If the scriptwriter needs to cut to reach about 52 s, cut in this order: "Past that? Probably more universe." (-5), then "On Earth," in line 2 (-2). An optional extra (falling "down" through a tunnel in Earth: you would swing to the other side and back, about forty-two minutes each way) was left out for length. Use it only as a swap for line 4, not as an extra line.

## Visual ideas (per beat): reuse first, one new element only
Candidate NASA public-domain photos (visual-artist picks from Wikimedia Commons, NASA PD only, credit pill on every photo scene):
- **P1 Hubble Ultra Deep Field** (2004, NASA/ESA). Credit "Image: NASA, ESA" or "Image: NASA". The owner/visual-artist should confirm which credit text to use (Hubble images are NASA PD, but ESA is co-credited).
- **P2 "The Blue Marble"**, Earth from Apollo 17 (NASA PD; also used in Ep14).
- **P3 ISS over Earth**, e.g. the ISS photographed from a departing Soyuz or Space Shuttle (NASA PD). Alternative: an astronaut floating inside the ISS (NASA PD).
- (Optional) **P4 Hubble eXtreme Deep Field** for line 6 if a different deep-space frame is wanted. Otherwise keep P1 with `continuous` zoom across lines 4-6 so it does not jump.

| # | Background | Cartoon elements (reuse from `cartoon.py`) | New? |
|---|-----------|---------------------------------------------|------|
| 1 | P1 Ultra Deep Field | `kid` pose stand on a `ground` strip at the bottom of the frame, mood wow; orange **arrow** under his feet pointing down; `headline` "BOTTOM OF THE UNIVERSE?"; `bubble` "UP? DOWN?" that gets a `cross` on "completely different". | arrow |
| 2 | P2 Blue Marble | Two orange **arrows** on opposite sides of the globe (top and bottom), both pointing at the centre; `tag` "DOWN" on each (max 2 labels); `headline` "DOWN = TOWARD EARTH". | arrow (reuse) |
| 3 | P3 ISS over Earth | `kid` with `suit: true`, `float: true`, `anim` slide_right (moving sideways); orange **arrow** under him still pointing at Earth; `headline` "FALLING... AND MISSING". | arrow (reuse) |
| 4 | P1 (continuous) | Small floating `kid` (suit, float); the **arrow** shrinks and spins slowly (angle keyframes); a faint `qmark` beside it; `headline` "WHICH WAY IS DOWN?". | arrow (reuse) |
| 5 | P1 (continuous) | Two `bubble`s "EDGE?" and "CENTER?", each crossed out with `cross`; `headline` "NO EDGE. NO CENTER." | none |
| 6 | P1 or P4 | Floating `kid` in the middle; the **arrow** as a radius line from the kid toward the top edge; `tag` "46 BILLION LIGHT-YEARS" (on-screen digits are OK, like Ep14 "8 HRS"); faint `qmark`s past the arrow tip ("probably more universe"); `headline` "EDGE OF WHAT WE SEE". | arrow (reuse) |
| 7 | P2 Blue Marble | `kid` stand on a `ground` strip, smile; the **arrow** points down at Earth again; `headline` "NO BOTTOM". | arrow (reuse) |
| 8 | P2 Blue Marble | End card: floating `kid` pose wave; `button` like / comment / subscribe (orange), staggered on the spoken words. | none |

**New `cartoon.py` builds: 1 element only, `arrow`.** It is a thick orange arrow with a #222 outline, keys x, y, angle (0 = down), length, plus optional `spin` / angle keyframes and `shrink` (scale keyframes). It is used in 7 of 8 scenes. Everything else (kid stand/wave/float/suit, ground, bubble, cross, qmark, tag, headline, credit, button, photo `continuous`) already exists. No upside-down kid (the kid has no rotation): the "opposite way" idea is shown with arrows only, so no new pose is needed. (Ep14 lost time building 7 new elements.)

Signature drawings: (1) the two opposite orange arrows on the Blue Marble, (2) the suited kid sliding sideways over the ISS photo with the arrow still pointing at Earth, (3) the spinning, shrinking arrow in the Ultra Deep Field, (4) "NO EDGE. NO CENTER." with crossed-out bubbles.

## Risks / facts to verify (fact-checker)
- **FC1** "Down means toward the planet's center": local "down" is the direction of gravity, roughly toward Earth's centre (Earth is not a perfect sphere, and plumb lines deviate slightly). The hedge "toward the planet's center" should be fine. Verify.
- **FC2** "Across the world, it points the opposite way": true for antipodal points. Verify the wording ("across the world" = the other side of the planet).
- **FC3** "Astronauts on the station are still falling, moving sideways so fast they keep missing Earth": ISS free fall / orbit (gravity at ISS height is about 90% of surface gravity; orbital speed about 28,000 km/h, not spoken). Verify.
- **FC4** "Between galaxies, gravity gets so weak that down barely means anything": hedged. Gravity never becomes exactly zero, and there is always some net pull. Check that "barely means anything" is fair, and soften it if needed (for example "there's no clear down").
- **FC5** (TWIST) "As far as we know, the universe has no edge and no center": standard cosmology (no known edge; the Big Bang was not an explosion from a centre point). Keep "as far as we know". Verify.
- **FC6** "About forty-six billion light-years": radius of the observable universe (about 46-46.5 billion ly, comoving). Verify the number, and that "how far we can see" is not mistaken for the 13.8-billion-year age.
- **FC7** "The only edge is how far we can see": the observable-universe horizon is a limit of what we can see, centred on the observer, and not a physical wall. Check the wording does not suggest a real boundary.
- **FC8** "Past that? Probably more universe": unknown but widely expected (the universe may be much larger or infinite). Keep "probably". Verify the hedge.
- **FC9** Hook myth "most think space has an up and down": it is a common belief, and lines 2-5 disprove it. No source needed beyond the physics.
- Photo licences: Hubble images need the NASA/ESA credit checked; Commons sometimes returns HTTP 429 (Ep14), so retry with backoff before falling back to a cartoon stand-in.
- Length risk: 133 words is near the top of the budget (Ep14 ran 145 wpm effective including pauses, so about 55 s). See the cut order above.
