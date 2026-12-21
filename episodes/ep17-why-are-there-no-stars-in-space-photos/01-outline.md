# Outline: Why Are There No Stars in Space Photos? (Short, ~1 min)

## Short setup (owner to confirm)
- Format: `short_vertical`, 1080x1920, target 50-55 s (8 lines, 125-135 words; Ep15: 133 words = 56.3 s final, so this draft aims low at 127).
- Reference look: short_vertical cartoon default (NASA PD photo backgrounds + flat outlined cartoons, as Ep13-16). **Not confirmed yet** - ASK: does the owner have a new reference video, or keep this look?
- Voice: ElevenLabs Adam - Dominant, Firm (eleven_v4), Kokoro am_adam 0.85 fallback. About 1 credit per character: this draft is ~690 characters, so about 700-800 credits (Ep15 used 763). **CONFIRM.**
- CTA line: yes - last line "If that surprised you, like, comment, and subscribe for more."
- Length: 8 lines, **127 words**. At Adam's ~154 wpm that is ~49.5 s of speech + ~5 s of gaps/end hold = **~54.5 s**. `prep_script.py` will confirm; if it WARNs over 55 s, cut L4 "open" or L3 "Take this one star." first.

## Title options
1. **Why Are There No Stars in Space Photos?** (39 chars) - recommended. It is the exact question people type into search, and the Short answers it head-on.
2. **No Stars in Moon Photos? Here's the Real Reason** (47 chars) - leans into the Moon-landing question without calling anyone silly.
3. **The Stars Were Never Missing From Space Photos** (46 chars) - states the payoff; more curiosity, less search match.

(vidIQ scoring not run - no paid tools used.)

## Hook (first ~16 s, owner's 3-beat rule, 1-line form for Shorts)
> L1: "You've seen space photos your whole life, but have you ever wondered why their sky is black, with no stars?"
> L2: "Most people think stars should be there, and some say that proves the photos are fake. But the reality is completely different."

Myth disproved: "a real space photo should be full of stars, so a starless black sky means the photo is fake." A very common belief, and one of the most repeated Moon-landing-hoax arguments. Tone: explain, never mock - the doubt is a fair question with a camera answer.

## The one thing we follow
**One orange star** (accent #FF7A1A, a small glowing dot) high in the corner of the frame.
- L1-L2: the star is "missing" - we see where it should be (dotted orange outline).
- L3: we zoom to the star: it IS shining, but its light is a thin trickle next to the sunlit Moon's flood.
- L4: the camera "blinks" (shutter opens and closes fast); the Moon's flood fills the photo, the star's trickle doesn't make it in - it stays black.
- L5: same thing in the viewer's world: phone + bright street light, the star fades out.
- L6: the Moon blocks the Sun (Artemis II) - the flood is gone, the camera stays open longer, and our orange star pops in, with many others.
- L7 / payoff: the orange star was there the whole time.

## Twist (~65-80% in, L6)
On 6 April 2026, flying behind the Moon, the Artemis II crew watched the Moon block the Sun. With nothing bright in view, **their photos showed stars**. Same space, same cameras - the only thing that changed was the bright thing in the frame.

## Payoff (answers the hook)
"The stars were never missing. The camera was just looking at something brighter."

## Beats / lines (no chapter table - Shorts have no chapter markers)
Times at ~154 wpm incl. ~0.5 s gaps (0.8 s after the question in L1) and ~1.5 s end hold. Scriptwriter may polish.

| # | ~Time | Words | Line (draft) | Visual idea | Pop labels (on the spoken word) |
|---|-------|-------|--------------|-------------|---------------------------------|
| 1 | 0.0-7.8 s | 18 | You've seen space photos your whole life, but have you ever wondered why their sky is black, with no stars? | Apollo 11 Aldrin-on-the-Moon photo (black sky); beanie kid looking up at it with a question mark | "NO STARS?" at *no stars* |
| 2 | 7.8-16.4 s | 21 | Most people think stars should be there, and some say that proves the photos are fake. But the reality is completely different. | Dotted orange outline where the "missing" star should be; a "FAKE?" tag with a question mark, then a big X over "FAKE?" on *reality* | "FAKE?" at *fake* |
| 3 | 16.4-23.0 s | 16 | Take this one star. It's shining, but next to the sunlit Moon, its light is tiny. | Zoom to the orange star; a thin orange trickle of light vs a huge white flood (sunbeam) off the Moon's surface | "TINY" at *tiny* |
| 4 | 23.0-30.5 s | 18 | The camera blinks open for a split second, set for the bright Moon. Too short for faint starlight. | Cartoon camera: shutter snaps open/shut; the flood rushes in, the star's trickle stops short; result card = bright Moon, black sky | "1/250 s" or "BLINK" at *split second* (see risks) |
| 5 | 30.5-36.1 s | 13 | Your phone does it too: next to a bright street light, the stars vanish. | Kid holding a phone up at night; street light glows; on the phone screen the stars fade out | "SAME THING" at *too* (optional) |
| 6 | 36.1-44.0 s | 19 | In April 2026, the Moon hid the Sun from the Artemis Two crew, and stars appeared in their photos. | Artemis II eclipse photo (Moon as a black disc with glowing rim, stars visible); orange star pops in on *stars*; credit pill "Image: NASA" | "ARTEMIS II" at *Artemis*, "APRIL 2026" at *April* |
| 7 | 44.0-49.6 s | 13 | The stars were never missing. The camera was just looking at something brighter. | Back to the Apollo photo; the orange star (and faint others) fade in above the horizon, then fade out as the "BRIGHTER" Moon flood returns | "NEVER MISSING" at *never missing* |
| 8 | 49.6-54.5 s | 10 | If that surprised you, like, comment, and subscribe for more. | Like / comment / subscribe end card (Ep13-16 style), kid waving | "SUBSCRIBE" at *subscribe* |
| | **Total** | **127** | | | ~54.5 s |

## Visual ideas (signature frames)
- The orange star's trickle vs the Moon's flood going into the camera - the key image (one drawing explains exposure without the word).
- The camera "blink": shutter open/shut in a few frames.
- Before/after: same black sky, then the orange star appearing when the bright thing is gone (Artemis II).
- Phone + street light: the everyday version.

### cartoon.py reuse vs new
- Reuse: `photo` + `credit` (anim none, per Ep15 lesson), `headline`, `tag`, `kid` (look_up, point, hold_up, wave, shrug; `suit` option for an astronaut if needed), `qmark`, `cross` (X over "FAKE?"), `arrow`, `sunbeam` (Ep16, as the Moon's bright flood vs a thin orange beam for the starlight), `torch` (Ep16, could stand in for the street light's glow), `glow` helper (the orange star), `button` (like/comment/subscribe), `panel`.
- New (keep small, stroked shapes not ImageFilter outlines): **`camera`** with a shutter that opens/closes on a keyed time (the "blink"); **`starfield`** - a scatter of small dots that fade in/out together, with one orange accent star; optionally a **`streetlight`** pole (or draw it from `torch` + a line) and a **phone** (could be a `panel` with a rounded frame, so maybe no new element).

### Public-domain images to fetch (upload.wikimedia.org; nasa.gov hosts are blocked; Commons returned HTTP 429 on every try today - use the 5/15/45 s backoff, and search when it calms down)
- Apollo 11, Aldrin on the Moon (AS11-40-5903, NASA PD) - classic black-sky photo. Not checked today (429).
- Artemis II eclipse from behind the Moon, 6 Apr 2026 (NASA PD as a NASA crew photo; check the file page licence - one crew member is Canadian, CSA also hosts copies at asc-csa.gc.ca). Not found on Commons yet (429). If no PD copy can be fetched, draw the eclipse as a cartoon (black disc + glowing rim + starfield) and keep the line, or use the safer backup below.
- Backup for the twist: ISS long-exposure star photos (e.g. Don Pettit's star trails, NASA PD) - well documented, but "long exposure on the ISS" is a weaker twist than Artemis II.

## Risks / facts to verify
- **Artemis II stars (twist)**: verified through several independent outlets in web search (NPR, CBS, National Geographic, Sky at Night, The Register, Planetary Society image library copy of NASA's caption: "Captured by the Artemis II crew during their lunar flyby on April 6, 2026, this image shows the Moon fully eclipsing the Sun. Also visible are stars, typically too faint to see when imaging the Moon."). The primary NASA page and planetary.org could not be opened directly (nasa.gov blocked; planetary.org and petapixel.com are outside the session's allowed network domains), so the fact-checker should confirm the exact caption. One search summary gave exposure details (Nikon Z9, f/2, 2 s, ISO 1600) and ~54 min of totality - **unverified, not used in the script**.
- Myth wording: "some say that proves the photos are fake" - keep it neutral; do not say "conspiracy theorists" or mock.
- "Blinks open for a split second": Apollo surface photos were short exposures (fast shutter, small aperture) for the sunlit surface. The exact speed (often quoted as ~1/250 s) is **not verified** - do not put "1/250 s" on screen unless the fact-checker confirms it; "BLINK" is the safe label.
- "Next to the sunlit Moon, its light is tiny": true for sunlit surfaces, suits and spacecraft; the eye also struggles (astronauts reported stars only when shaded). Fine as stated.
- "Your phone does it too": true for normal phone shots near bright lights; some night modes take long exposures and can catch bright stars, which actually supports the point. OK for a Short.
- Spoken "Artemis Two" (so the voice does not say "Artemis eye-eye"); on screen "ARTEMIS II".
- Topic is not a repeat of Ep13-16 (aliens, survival without a suit, bottom of the universe, seasons).
- Backlog source NASA Earth Observatory "Where are the stars?" (2011) could not be opened (nasa.gov blocked); the explanation is standard and also given by the Planetary Society article in the backlog.

Sources (light research, via search results): [NPR](https://www.npr.org/sections/the-picture-show/2026/04/07/nx-s1-5775935/picture-show-moon-eclipse-photos), [CBS News](https://www.cbsnews.com/news/artemis-ii-earthset-moon-eclipse-photos/), [National Geographic](https://www.nationalgeographic.com/science/article/artemis-ii-new-earthrise-earthset-eclipse), [Sky at Night](https://www.skyatnightmagazine.com/news/artemis-ii-solar-eclipse-image), [Planetary Society image library](https://www.planetary.org/space-images/solar-eclipse-from-orion), [Planetary Society: why are there no stars](https://www.planetary.org/articles/why-are-there-no-stars), [NASA Earth Observatory 2011](https://earthobservatory.nasa.gov/blogs/earthmatters/2011/09/28/where-are-the-stars/), backlog notes in `channel/ideas.md`.
