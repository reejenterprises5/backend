# Outline: Earth Is Closest to the Sun in January. So Why Is It Cold? (Short, ~1 min)

## Short setup (owner to confirm)
- Format: `short_vertical`, 1080x1920, target 50-55 s (Ep15: 8 lines, 53.3 s planned / 56.3 s final).
- Reference look: default short_vertical cartoon look (darkened NASA photo background + outlined flat cartoons, big outlined headlines, "Image: NASA" credit pill), as in Ep13/Ep15. **Not confirmed yet** - ASK: does the owner have a new reference video, or keep this look?
- Voice: ElevenLabs "Adam - Dominant, Firm" (`eleven_v4`), the Shorts default since 2026-12-19. About 1 credit per character: this script is ~700 characters, so about 700-800 credits (Ep15 used 763). Fallback: Kokoro `am_adam` 0.85. **CONFIRM.**
- CTA line: yes - last line "If that surprised you, like, comment, and subscribe for more."
- Length: 8 lines, **127 words** (target 125-135). At Adam's ~154 wpm that is ~49.5 s of speech + ~4.4 s of gaps/end hold = **~54 s**. `prep_script.py` will confirm; cut L1 "in January" or L5 "packed" if it WARNs over 55 s.
- Deadline: must be public by about 1-2 Jan 2027 (perihelion is 3 Jan 2027, ~02:33 UTC = evening of 2 Jan in the Americas). Ep14/15 took 24-28 h end to end, so fast gate answers matter.

## Title options
1. **Earth Is Closest to the Sun in January. So Why Is It Cold?** (56 chars) - recommended. It names the surprising fact and the question together, and matches what people search around 3 Jan.
2. **Why Is Winter Cold If Earth Is Closest to the Sun?** (51 chars) - shorter, more search-like.
3. **Seasons Aren't About Distance (Here's Why)** (42 chars) - states the myth-buster directly. Evergreen, but less timely.

(vidIQ scoring not run - no paid tools used.)

## Hook (first ~14 s, owner's 3-beat rule, 1-line form for Shorts)
> L1: "You've felt winter your whole life, but have you ever wondered why it's cold in January, when Earth is closest to the Sun?"
> L2: "Most people think seasons come from distance, but the reality is completely different."

Myth disproved: "seasons are caused by Earth's distance from the Sun" (a widely held belief, common in surveys of adults and students alike).

## The one thing we follow
**One orange sunbeam** (accent #FF7A1A) landing on the beanie kid's patch of ground.
- L3: the beam travels from Sun to Earth; the distance barely changes.
- L4: the beam meets a tilted Earth.
- L5 (summer): beam comes down steep -> a small, bright orange patch around the kid.
- L6 (winter): the same beam comes in low and slanted -> a long, pale, stretched patch (flashlight-on-paper demo).
- L7: the beam hits Australia steeply at the same moment -> summer there.
- L8 / payoff: beam angle shown as the answer.

## Twist (~75-80% in, L7)
Right now, in the same January, at the same closest distance, **Australia is having summer**. If distance caused seasons, the whole planet would have summer at once.

## Payoff (answers the hook)
"Seasons aren't about distance. They're about angle."

## Beats / lines (no chapter table - Shorts have no chapter markers)
Word counts at ~154 wpm; times are estimates incl. ~0.5 s gaps (0.8 s after the question in L4).

| # | ~Time | Words | Line (draft, scriptwriter may polish) | Visual idea | Pop labels (on the spoken word) |
|---|-------|-------|----------------------------------------|-------------|---------------------------------|
| 1 | 0.0-9.5 s | 23 | You've felt winter your whole life, but have you ever wondered why it's cold in January, when Earth is closest to the Sun? | Beanie kid shivering in snow (cartoon) over a darkened Sun photo; orange "CLOSEST" arrow pointing between Earth and Sun | "JANUARY" at *January*, "CLOSEST?" at *closest* |
| 2 | 9.5-15 s | 13 | Most people think seasons come from distance, but the reality is completely different. | Cartoon orbit: Earth near Sun = "SUMMER", far = "WINTER" (the myth), then a big orange X over it | "DISTANCE?" at *distance* |
| 3 | 15-21 s | 15 | Earth's distance from the Sun only changes by about three percent. Too little to matter. | Near-circular orbit drawn TO SCALE (barely an oval); two measuring lines almost the same length | "~3%" at *three percent* |
| 4 | 21-28 s | 16 | The real reason? Earth is tilted, about twenty-three degrees, and it always leans the same way. | Blue Marble photo of Earth with an orange axis line tilting over; angle arc | "TILT 23°" at *twenty-three degrees* |
| 5 | 28-35 s | 18 | In summer, your half leans toward the Sun, so light comes down steep, packed into a small patch. | Split panel: kid in sunshine; orange beam falling steeply onto a small, bright square of ground | "SUMMER" at *summer*, "STEEP" at *steep* |
| 6 | 35-42 s | 18 | In winter, you lean away, so the same light comes in low and spreads thin over more ground. | Same beam now slanted; patch stretches out, orange fades pale. Flashlight-on-paper inset (upright = small bright circle, tilted = long dim oval) | "WINTER" at *winter*, "SPREAD THIN" at *spreads thin* |
| 7 | 42-49 s | 14 | That's why Australia has summer right now. Seasons aren't about distance. They're about angle. | Earth photo turns to show the southern half lit; a second kid in sunglasses on an Australian beach; then "ANGLE" headline with the beam | "AUSTRALIA: SUMMER" at *Australia*, "ANGLE" at *angle* |
| 8 | 49-53.5 s | 10 | If that surprised you, like, comment, and subscribe for more. | Like / comment / subscribe end card (Ep13-15 style), kid waving | "SUBSCRIBE" at *subscribe* |
| | **Total** | **127** | | | ~54 s |

## Visual ideas (signature frames)
- The orange sunbeam square: small + bright (summer) vs long + pale (winter) on the same patch of ground - the key image.
- Flashlight on paper: upright circle vs tilted oval (easy to read in one glance).
- To-scale orbit that looks like a circle, with the "~3%" label - kills the myth visually.
- Tilted Earth with orange axis, then the southern half lit for the Australia twist.

### Public-domain images to fetch (use upload.wikimedia.org; nasa.gov hosts are blocked; Commons may return HTTP 429, so retry 5/15/45 s)
- Earth - Apollo 17 "Blue Marble" (NASA, PD): https://upload.wikimedia.org/wikipedia/commons/9/97/The_Earth_seen_from_Apollo_17.jpg (checked: HTTP 200). Bonus: it was taken 7 Dec 1972, in southern summer, so the south is lit - fits L7.
- Sun - NASA SDO/AIA (PD): https://upload.wikimedia.org/wikipedia/commons/b/b4/The_Sun_by_the_Atmospheric_Imaging_Assembly_of_NASA%27s_Solar_Dynamics_Observatory_-_20100819.jpg (got HTTP 429 on the check - retry).
- Everything else (snow, beach, orbit, flashlight, beams) as cartoons with existing `cartoon.py` elements (kid poses, arrow, tag, headline, credit) - avoid new elements where possible to keep visuals fast for the deadline.

## Risks / facts to verify
- Perihelion 3 Jan 2027, ~02:33 UTC, ~147.1 million km (EarthSky, Farmers' Almanac; timeanddate gives ~02:38 UTC). The script says only "in January", so the exact minute does not matter.
- "About three percent": perihelion ~147.1 M km vs aphelion ~152.1 M km = ~3.3% (distance). Sunlight intensity changes by ~6-7% - do not say "3% less sunlight".
- Tilt: ~23.4°; "about twenty-three degrees" is fine. "Always leans the same way" = axis points the same direction in space all year (true over a year; precession is ~26,000 years).
- Day length is a second reason (longer summer days). The script leaves it out for time; the fact-checker may want a hedge. Option: add "and days are longer" to L5 (+4 words).
- "Your half" / "it's cold" assumes a Northern Hemisphere viewer; L7 covers the south. OK for a Short.
- Orbit drawings must not exaggerate the ellipse (that would teach the myth again).
- "Flashlight" vs "torch": the line no longer says either; the visual shows it.
- Deadline risk: if it misses 1-2 Jan, it still works as an evergreen "why we have seasons" Short; the title can drop the January angle then.

Sources (light research): [EarthSky perihelion 2027](https://earthsky.org/tonight/earth-comes-closest-to-sun-every-year-in-early-january/), [timeanddate](https://timeanddate.com/astronomy/perihelion-aphelion-solstice.html), [Farmers' Almanac](https://www.farmersalmanac.com/aphelion-and-perihelion), backlog notes in `channel/ideas.md`.
