# Outline: How your phone knows which way is up - the accelerometer (vertical Short, target ~50 s, hard max 60 s)

Format: STANDALONE vertical Short (9:16, 1080x1920). No channel intro. Voice: **Kokoro `am_adam`, speed 0.85** (channel default since 2026-12-06, `channel/voice/config.json`).
Word budget (owner rule after Ep 6): **<= 115 words including the CTA line**. Draft below = **114 words in 7 paragraphs** (one paragraph = one scene).
Source: owner-chosen topic; myth/twist ideas reused from the earlier long-form version on another branch ("Your Phone Can't Feel Gravity (Here's What It Feels)"), rewritten fresh for the Short. No analytics yet (`channel/analytics/` empty). **Topic demand: estimated** (vidIQ not used - costs credits). "How does my phone know which way is up / screen rotation" is a common everyday question; the "it can't feel gravity" angle is the gap (most explainers stop at "it detects gravity").

## Title options
1. **Your Phone Can't Feel Gravity** (29 chars) - RECOMMENDED. Names the myth the Short busts, true (an accelerometer measures the push, not gravity), short enough to read on a Shorts thumbnail; same myth-buster shape as Ep 5 and Ep 6.
2. **How Your Phone Knows Which Way Is Up** (36) - the plain search phrase; safest for search, least curiosity.
3. **There's a Tiny Weight Inside Your Phone** (39) - curiosity from the hidden object; true, does not spoil the twist.
4. **Why Your Phone Reads Zero When You Drop It** (42) - the proof as a title; strong but gives the twist away.

(vidIQ title scoring not run - credits.)

## Hook (owner's rule, paragraph 1)
"You've used your phone your whole life, but have you ever wondered how it knows which way is up? Many people think it feels gravity, but the reality is completely different."
- **31 words**, about 11-12 s. One word over the ~30 guide; the topic phrase "which way is up" is kept because it matches the title/search phrase. (Trim option if needed: none without breaking the pattern; trims are taken elsewhere.)
- 3 beats: familiar (your phone, your whole life) -> "have you ever wondered how it knows which way is up?" -> myth "it feels gravity" -> "the reality is completely different".
- "Many people think" (not "Most"), as the owner chose for Ep 6.
- Why this myth: it is what nearly everyone (and many tech explainers) would say. The Short shows it is wrong in an exact physics sense: the chip senses the push of whatever holds the phone up; in free fall, with gravity still acting, it reads close to zero.

## The one thing we follow
**The tiny orange weight** inside the accelerometer chip (the only orange on screen until the payoff arrow). P2: we zoom into the phone and find it sitting on springs; it sags a little. P3: comb fingers measure its sag in three directions; turn the phone and the sag shifts, the screen rotates. P4 (twist): gravity arrows pull chip and weight the same; the sag really comes from the hand pushing the chip up. P5: the phone falls, nothing pushes, the weight floats to the middle and the reading drops close to zero. P6: back in the hand, the weight sags again; orange push arrow from the hand.
(No character name: "Wally the Weight" from the long version costs words; optional on-screen eyes on the weight - see Owner decisions.)

## One thing the viewer takes away
Your phone finds "down" by feeling the push of whatever holds it up, measured by a tiny weight on springs - not by sensing gravity itself.

## Twist (P4, starts ~0:25, reveal line lands ~0:30 = ~63%; proof P5 to ~0:38 = ~78%)
"Here's the twist: gravity pulls the chip and weight equally. The sag is your hand pushing up." Then the proof: drop it, nothing pushes, the reading falls close to zero (like an astronaut - on screen only).

## Payoff
"Your phone can't feel gravity, only what holds it up." (answers the hook: it does not feel gravity; it knows "up" from the push.)

## Paragraph outline (one paragraph = one scene; draft wording guides the scriptwriter, not the final script)
Timing estimate: Ep 6 measured ~2.8 spoken words/s for am_adam 0.85 in the preview, plus ~1.1-1.2 s per paragraph from build_timing pauses (Ep 6: 130 words / 8 paragraphs = 57.5 s final; Ep 4: 118 words / 5 paragraphs = 49.2 s).

| # | Time (est.) | Beat | Draft words | Words | Visual idea (background + elements on top) |
|---|------|------|-------------|-------|------------------|
| 1 | 0:00-0:12 | Hook | "You've used your phone your whole life, but have you ever wondered how it knows which way is up? Many people think it feels gravity, but the reality is completely different." | 31 | **Blue Marble** (`blue_marble_apollo17.jpg`) full-bleed, Ken Burns, dark tint, credit "Photo: NASA". Recurring "you" `cartoon_person` (e.g. green hoodie, cap) holding a phone (rounded `poly`); phone `rotate`s to landscape, screen content flips. On "Many people think": white `force_arrow` down toward Earth, caption "feels gravity?"; on "completely different" a big X. |
| 2 | 0:12-0:19 | The weight | "Inside your phone, a tiny weight sits on springs. Hold it still, and the weight sags." | 16 | `camera` zoom into the phone -> **plain dark navy** chip cutaway (#0B1426): grey chip outline, label "accelerometer"; the **orange weight** (box) between zig-zag springs (`poly`); it sinks a few px. Small inset: phone in the cartoon hand. |
| 3 | 0:19-0:25 | Combs + 3 axes | "Tiny combs measure the sag in three directions, so it knows which way is down." | 15 | Same dark cutaway, closer: interlocking comb fingers (`poly`) beside the weight, the gaps glow white as it moves; three axis arrows X/Y/Z. Quick cut: phone tilts, weight slides, screen rotates (callback to the hook). Caption "measures the gaps". |
| 4 | 0:25-0:32 | TWIST | "Here's the twist: gravity pulls the chip and weight equally. The sag is your hand pushing up." | 17 | **Blue Marble** low in frame (gravity points to Earth's centre). Two equal white down arrows (chip + weight) -> no change; then an **orange `force_arrow` up from the hand** pushes the chip; the weight lags = sag. Caption "it feels the PUSH". |
| 5 | 0:32-0:38 | Proof: free fall | "Drop it, and nothing pushes. The weight floats, and the reading falls close to zero." | 15 | Plain dark sky/stars background: phone `move`s down toward a cushion (no smashing); inside view, the orange weight floats to the centre; `counter` 1.0 g -> ~0 g, label "close to 0". Corner inset: floating astronaut (cartoon_person in white suit or optional NASA photo) - "like an astronaut" as caption only. |
| 6 | 0:38-0:43 | Payoff | "Your phone can't feel gravity, only what holds it up." | 10 | Back to the hand (Blue Marble or `australia_blue_marble.jpg` background): weight sags again; big **orange up-arrow** from the hand. Bold white caption "It feels the PUSH, not gravity." |
| 7 | 0:43-0:48 | CTA | "If that surprised you, like, comment, and subscribe for more." | 10 | `channel/library/scene-templates/end-cta.json`: Blue Marble tinted, same "you" character waving, LIKE / COMMENT / SUBSCRIBE buttons (orange SUBSCRIBE pressed). Retime to the words. |

**Total: 114 words incl. CTA; estimated ~47-50 s final** (speech ~40 s + ~8 s build_timing pauses; 7 paragraphs vs Ep 6's 8). Hard max 60 s leaves ~10 s margin.
Trim plan if the real voice runs long (> ~53 s): P3 "in three directions" -> on-screen X/Y/Z only (-3); P2 cut "tiny" (-1); P5 "and the reading falls" -> "reading" (-2). Never cut the hook's 3 beats, the twist line, the free-fall proof, the payoff or the CTA.
New visual beat every 5-8 s (hook has a change at ~0:06 on "Many people think").

## Chapters (pipeline table; Shorts exempt from the 0:30 rule, no chapter markers published)
| # | Chapter | Covers | Sec |
|---|---------|--------|-----|
| 1 | Hook | 3-beat hook; myth "it feels gravity" | 12 |
| 2 | The weight | Tiny weight on springs inside the chip sags | 7 |
| 3 | Combs + 3 axes | Combs measure the sag in 3 directions -> knows down; screen rotates | 6 |
| 4 | Twist | Gravity pulls both equally; sag = your hand pushing up | 7 |
| 5 | Proof: free fall | Dropped: nothing pushes, reading ~0 (astronaut) | 6 |
| 6 | Payoff | Can't feel gravity, only what holds it up | 5 |
| 7 | CTA | Like, comment, subscribe + end card | 5 |
| | **Total** | | **48** |

## Visual ideas (map + cartoon look; free/local only)
Bold white captions centred mid-screen (max ~3 labels), nothing in the bottom 140 px, ONE orange #FF7A1A accent = the weight (and the push arrow, which is "what it really feels").
- **Phone + chip cutaway** (signature): rounded-rect phone (`poly`), camera zoom into it; chip = grey box; orange weight between zig-zag springs; comb fingers. Suggest saving a reusable `channel/library/drawings/phone.png` (flat cartoon phone, front view) and the chip cutaway as a scene template (`channel/library/scene-templates/accelerometer-chip.json`) for future phone/sensor topics.
- **Force arrows**: white equal gravity arrows vs the orange push arrow - the whole twist in one picture.
- **Screen rotation**: the phone turning sideways in the hand (hook + P3 callback).
- **Free-fall counter**: `counter` 1.0 -> 0.0 with suffix " g", phone falling onto a cushion.
- **Backgrounds**: Blue Marble (`channel/library/photos/blue_marble_apollo17.jpg`) for hook, twist, payoff, CTA (gravity points to Earth's centre); plain dark navy for the chip close-ups (P2-P3) and starry dark for free fall (P5).
- **New photo (optional, list only, not downloaded)**: a public-domain NASA astronaut floating, e.g. Wikimedia Commons `File:Bruce McCandless II during EVA in 1984.jpg` (NASA, public domain) or a NASA photo of an astronaut floating inside the ISS - for the P5 inset. Fetch via upload.wikimedia.org 1920 px thumbnail, add to `channel/library/photos/` + CREDITS ("Photo: NASA"). A cartoon astronaut (`cartoon_person`, white suit) works if we skip the photo. Real microscope photos of MEMS chips are usually NOT public domain - draw the chip instead.

## Risks / facts to verify (fact-checker)
1. **"Many people think it feels gravity"** - is this a common belief? (Most explainers say the accelerometer "detects/measures gravity"; check that our reframing is fair and the myth is real.)
2. **Accelerometer measures proper acceleration (the support push), reads ~0 in free fall** - confirm wording "can't feel gravity, only what holds it up"; keep "close to zero" (air drag, sensor offset). Equivalence principle.
3. **"Gravity pulls the chip and weight equally"** - strictly, equal *acceleration* (forces differ with mass). Fact-checker may prefer "the same way" or "both the same". Same word count.
4. **"Tiny weight sits on springs"** - MEMS proof mass on silicon flexure springs; "sags" when held still (displaced toward the ground relative to the case). Confirm.
5. **"Tiny combs measure the sag in three directions"** - capacitive comb fingers; 3-axis accelerometers in most phones; the Z axis is often a see-saw plate rather than combs - acceptable simplification? Hedge "most phones" on screen if needed.
6. **"So it knows which way is down"** (when still) - yes for orientation; screen rotation also uses other sensors in some phones (gyroscope) - keep the claim to "down".
7. "Drop it" - visual must show a soft landing (cushion); do not encourage dropping phones.

## Owner decisions
1. **Title** - recommend #1 "Your Phone Can't Feel Gravity".
2. **Myth** - recommend "it feels gravity" (sets up the twist directly). Alternative: "a tiny ball rolls inside / it uses the compass" (easier to disprove but weaker twist).
3. **Astronaut** - recommend caption only (keeps 114 words); speaking "like an astronaut" adds 3 words (117, over the 115 cap unless something else is cut).
4. **The weight as a character** - recommend a plain orange weight (optional tiny eyes); naming it "Wally the Weight" costs ~3 words.
5. **Astronaut photo** - recommend a free NASA public-domain photo for the P5 inset (listed above); otherwise a cartoon astronaut.
