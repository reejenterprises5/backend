# Outline: Why Do We Only See One Side of the Moon? (Short, about 52 s)

## Short setup (owner to confirm)
- Format: YouTube Short, vertical 1080x1920, 50-55 s (same as Ep23)
- Reference look: same as Ep23 (flat outlined cartoons, beanie kid, real NASA photos, dark subtitles with a light outline, no 3D). Reference video: none, unless the owner sends one
- Voice: ElevenLabs "Adam - Dominant, Firm" (eleven_v4), 663 characters, so about 663 credits
- CTA line: yes, "If that surprised you, like, comment, and subscribe for more."
- Length: 9 lines, 121 words, estimate 51.9 s. Recent finals ran up to 3.3 s over, so expect 52-55 s

## Title options
1. **Why Do We Only See One Side of the Moon?** (40) - recommended: the owner's topic, and the plain question people ask
2. The Moon Does Spin. So Why Only One Side? (41) - leads with the myth, but gives away line 2
3. The Far Side of the Moon Isn't Dark (35) - short, but it is about the twist, not the main question

(No vidIQ scores: not used.)

## Hook (about 12.1 s)
"You've seen the Moon your whole life, but have you ever wondered why we only see one side? Many think it doesn't spin, but the reality is completely different."

Myth tested: the Moon doesn't spin. Line 2 answers it, and line 4 shows that a Moon without spin would do the opposite.

## The one thing we follow
An **orange flag** planted in the middle of the Moon's near side. The question in every scene is: where does it point?
- Lines 1-2: it points at the kid all the way around, so the Moon must be turning.
- Line 3: the kid carries the flag around a chair and does the same thing himself.
- Line 4: without spin, the flag stops following the kid and ends up pointing away.
- Line 5: the flag sweeps past the kid again and again, slows, and settles on him.
- Lines 6-7: we go around to the far side, where the flag is out of sight.
- Line 8: back to the orbit, with the flag on the kid.

Nothing else is orange except the SUBSCRIBE button. The flag is plain, with no country or mission markings.

## Beats
Draft lines only; the scriptwriter polishes them. Seconds are estimates (154 words a minute plus the pipeline's pauses).

| # | Draft line | Sec | What moves |
|---|---|---|---|
| 1 Hook | You've seen the Moon your whole life, but have you ever wondered why we only see one side? Many think it doesn't spin, but the reality is completely different. | 12.1 | From frame one, the real near side rises over the hill with the orange flag waving on it; the kid waves back. "WHY ONE SIDE?" pops. A "DOESN'T SPIN?" sign is crossed out on "completely" |
| 2 One spin, one trip | It spins once about every twenty-seven days, matching one trip around Earth. | 5.0 | Orbit view from above. The Moon makes one full lap and one full turn, flag on the kid throughout. Label "1 TRIP = 1 SPIN" |
| 3 Try it | Walk around a chair, always facing it. After one lap, you've turned once. | 5.4 | A room from above: the chair takes Earth's place, the kid takes the Moon's, holding the flag toward the chair. He faces the door, window, clock and plant in turn; each lights up |
| 4 No spin | If the Moon didn't spin, we'd see all its sides. | 4.2 | Orbit view, label "IF IT DIDN'T SPIN". The flag stays aimed at one edge of the frame while the Moon circles. After half a lap it points away and the kid sees the back |
| 5 Why they match | It once spun faster. Earth's gravity stretched it slightly, and the drag slowed it to match. | 6.6 | Close-up: the Moon spins fast and the flag whips past the kid. It stretches a little, white pull arrows tug on the bulge, the spin slows, and the flag settles on the kid. Label "STRETCH EXAGGERATED" |
| 6 **Twist** | And the far side isn't dark. It gets about as much sun. | 5.0 | Real photo from a million miles out: the sunlit far side in front of Earth. A "DARK SIDE" sign pops and is crossed out. The flag is hidden behind the Moon |
| 7 Two faces | It just looks different: fewer dark plains. | 3.1 | The two real faces side by side, tags "NEAR SIDE" (with the flag) and "FAR SIDE". The dark plains on the near side get a white outline |
| 8 **Payoff** | So we see one side because the Moon spins once per trip. | 5.0 | Orbit view again, one smooth lap with a dotted trail and the flag on the kid. Headline "ONE SPIN PER TRIP" |
| 9 CTA | If that surprised you, like, comment, and subscribe for more. | 5.4 | Back to the hill and the near side. The kid waves, the flag waves back; three buttons pop on their words (LIKE and COMMENT white, SUBSCRIBE orange) |

Total with the 0.5 s lead-in: 121 words, 663 characters, 51.9 s.

## Twist (starts about 33 s, 64%)
The side we never face is not a dark side. It has day and night like ours, and one real photo shows it in full sunlight.

## Payoff
"So we see one side because the Moon spins once per trip."

## Visual ideas
- **The orbit in a tall frame:** a circle seen from above the north pole, centre (540, 850), radius about 320. With a Moon of radius 80 it spans x 140-940 and y 450-1250, so it stays under the headlines (y 160-440) and above the subtitles. Moon and spin both go anticlockwise. Tag "NOT TO SCALE".
- **The kid on Earth:** he stands upright, about 170 px tall, in front of a small Earth (radius about 110) at the centre. He stays upright and only turns his eyes to follow the Moon. The flag aims at the middle of Earth, so it always aims at him.
- **Showing the spin:** one dark patch and one crater on the cartoon Moon, or the turning cannot be seen.
- **Subtitles:** a plain pale blue-grey area fills the frame from y 1365 down in every scene (hill, floor or panel), so y 1400-1540 is always clear and light.
- **Reuse** from `pipeline/cartoon.py`: kid, `orbit`, `disc` (globe, and photo discs), `space`, arrow, cross, tag, headline, button, credit. **Likely new:** a Moon with an orange flag that can turn on its own while it circles; the room from above with the kid and chair; the stretching Moon.

Photos, 2 files, both opened and downloaded from www.nasa.gov:

| Photo | Use | Size | Credit on the page |
|---|---|---|---|
| Near side and far side together, from Lunar Reconnaissance Orbiter observations [1] | Near side in lines 1 and 9, both in line 7 | 1600x790, so each face is about 780 px wide; do not enlarge it | NASA/JPL-Caltech |
| Far side crossing in front of Earth, DSCOVR EPIC, 16 July 2015 [2] | Line 6 | 2048x2048 | NASA/NOAA |

- NASA's other pages credit the Lunar Reconnaissance Orbiter faces to NASA/GSFC/Arizona State University (Search). Use the credit on the page the file comes from.
- The EPIC photo has a thin green fringe on the Moon's right edge, from combining three exposures. Mute the green; leave the rest alone.
- Backup: Artemis II photo of the near side, 8256x5504, credit NASA [3]. It is seen from an angle and shows some of the far side, so it does not match the view from Earth.

## Different from earlier Shorts
- First Short with the Moon as its subject (Ep20 only flew past it). Ep16 also used an orbit, but for the seasons; here the question is which way the Moon faces.
- Ep23 followed a line of sight from the kid outward. Here the pointer sits on the Moon and points back at the kid.
- Ep23 was about why the sky is dark. Keep "isn't dark" in line 6 about sunlight on the Moon only.

## Facts to verify
"Read" = opened directly. "Search" = seen only in search results. "Calculated" = our own reasoning.

| Claim | Status | Basis | Fallback line |
|---|---|---|---|
| Many think the Moon doesn't spin | Read | Survey of French-speaking Belgians, over 3000 questionnaires: about a third agreed that the Moon always shows the same face, and half of those wrongly concluded it does not rotate [4]. Supports "many", not "most" | "You might think it doesn't spin" |
| One trip takes about 27 days | Read | 27.32 days, measured against the stars [5] | none |
| One spin matches one trip | Read | NASA: the Moon is tidally locked, so its orbit and its rotation take the same time [2] | none |
| Around a chair, always facing it, you turn once | Calculated | One lap swings your facing direction through 360 degrees. No source found for the chair version | none |
| Without spin we'd see all its sides | Read + Calculated | If the Moon did not rotate, its face would change over the course of an orbit [6]; our geometry agrees | "If the Moon didn't spin, its face would keep changing." |
| It once spun faster | Read | "The Moon originally rotated at a faster rate" [7] | none |
| Gravity stretched it, and the drag slowed it to match | Read | Bulges and their turning force [6]; friction from the stretching slowed the spin until it locked [7] | "Earth's gravity slowed it until they matched." |
| The far side gets about as much sun | Read | Both sides get "almost equal amounts of light directly from the Sun" [8]; the EPIC photo shows the far side lit [2] | none |
| The far side has fewer dark plains | Read | NASA: it "lacks the large, dark, basaltic plains" [2]. About 1% of the far side against 31% of the near side [8] | none |

**Weakest spots**
- **"We only see one side"** (the owner's topic) is slightly simplified. The Moon wobbles a little as seen from Earth, so about 59% can be seen over time (Read [6], [8]). Suggested fix: one sentence in the video description.
- **Line 5** squeezes a long process into 16 words. "Drag" means friction inside the Moon, not air. The faster early spin was read only on Wikipedia.
- **The payoff** gives the direct reason; line 5 gives the reason behind it. The scriptwriter must keep both.

Wording limits
- Say "far side". "Dark side" appears only on the sign that is crossed out.
- Never say we can't see any of the rest, or that nobody has seen the far side.
- Keep "about" in lines 2 and 6. Do not say "month" for 27 days: full Moon to full Moon takes about 29.5 days.
- Do not say why the far side has fewer dark plains; that is still being studied.
- The flag is a cartoon marker, not an Apollo flag. Do not mention Apollo.

Left out to keep the pace: the first photos of the far side, by the Soviet probe Luna 3 in October 1959 (Read [2], [8]). Spare line, 7 words: "We first saw it in nineteen fifty-nine." It fits only if another line gets shorter.

## Sources
1. https://www.nasa.gov/image-detail/e1-moon-near-far/ (photo opened; caption and credit read from NASA's data for this page)
2. https://www.nasa.gov/feature/goddard/from-a-million-miles-away-nasa-camera-shows-moon-crossing-face-of-earth (page and photo opened)
3. https://www.nasa.gov/image-article/the-near-side-of-the-moon/ (text and photo opened)
4. Belgian astronomy survey: https://arxiv.org/abs/1308.3963 (relevant passages of the PDF read)
5. https://en.wikipedia.org/wiki/Orbit_of_the_Moon (read through a page summary)
6. https://en.wikipedia.org/wiki/Tidal_locking (relevant passages read)
7. https://en.wikipedia.org/wiki/Moon (relevant passages read)
8. https://en.wikipedia.org/wiki/Far_side_of_the_Moon (read through a page summary)

Could not open (blocked in this session): science.nasa.gov (including its tidal locking page), svs.gsfc.nasa.gov, pbs.org, nbcnews.com. Search results from the NASA, PBS and NBC pages agree with the claims above.
