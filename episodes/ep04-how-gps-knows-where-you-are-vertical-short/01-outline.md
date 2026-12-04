# Outline: How GPS knows where you are (vertical Short, ~0.85 min / ~52 s, max 60 s)

Format: STANDALONE vertical Short (9:16). No channel intro. Target 110-125 spoken words at Kokoro af_heart, speed 0.85 (about 125-130 wpm in practice, so 112 words is about 52 s). Aim for 112; do not go above 125.
Source idea: `channel/ideas.md` rank 2 (myth: the phone talks to satellites; reality: receive-only, timing from 4+ satellites).

## Title options
1. **Your Phone Never Talks to GPS** (30 chars) - RECOMMENDED. States the myth-buster in plain words, true, instantly surprising.
2. **How GPS Really Finds You** (25) - the plain question a 14-year-old would search.
3. **GPS Only Listens. Here's How.** (29) - short, curiosity-first, accurate.

(vidIQ scoring not run; no tool call made. Manager may score if available.)

## Hook (owner's rule, used verbatim)
"You've used GPS your whole life, but have you ever wondered how it finds you? Most people think your phone sends a signal to a satellite, but the reality is completely different."
- 32 words, roughly 14-15 s at 0.85 speed, so a little over the 12 s guideline. Same issue as Ep 3. Kept verbatim because the owner's wording was given exactly. If the owner wants it under 12 s, the only safe trim is "You've used GPS your whole life, but how does it find you?" (the script step should not change this without approval).
- Familiar: GPS. Question: how does it find you? Myth: your phone sends a signal to a satellite.

## The one thing we follow
**One orange time-stamped radio signal** travelling from a satellite down to the phone - it carries "I sent this at exactly this time", and how late it arrives is what gives the distance.

## One thing the viewer takes away (one sentence)
Your phone never shouts to a satellite; it only listens to time stamps, and how late each one arrives tells it how far away that satellite is.

## Twist (~70% in)
The phone's own clock is cheap and a bit wrong, and light covers about 300 metres in one millionth of a second, so a tiny clock error means a huge position error. That is why GPS needs a fourth satellite: three give the position, the fourth fixes the phone's clock.

## Payoff
"So your phone never says a word. It just listens to the time, from at least four satellites, and works out where you are."

## Beat list (timed; times assume ~130 wpm, confirm at the voice step)
| # | Time | Beat | What happens on screen | Words |
|---|------|------|------------------------|-------|
| 1 | 0:00-0:15 | Hook | Stickman holding a phone; a dotted "shout" arrow going up to a satellite gets a big X; "?" appears. Owner's hook verbatim. | 32 |
| 2 | 0:15-0:22 | Satellites only broadcast | Satellite sends orange signal rings down; label "time stamp". Phone just sits there with an ear drawn on it. Say: satellites constantly broadcast the time they sent the signal; the phone only listens. | ~14 |
| 3 | 0:22-0:30 | Delay = distance | Orange signal arrives at phone with a clock showing a small gap. Say: later arrival means farther away; the signal travels at the speed of light, so the delay times that speed is the distance. | ~16 |
| 4 | 0:30-0:37 | Circles meet | One satellite = a circle of possible spots on a simple map; a second and third circle cross at one dot (orange, with the stickman on it). Say: three distances cross at one spot. | ~14 |
| 5 | 0:37-0:46 | TWIST | Phone's clock drawn wobbling; "1 millionth of a second = 300 m" label; circles slip apart, then a fourth satellite snaps them back to one point. Say: your phone's clock is cheap; a tiny error means hundreds of metres; the fourth satellite fixes it. | ~22 |
| 6 | 0:46-0:52 | Payoff + close | Stickman on dot, four satellites above, no arrow going up. Payoff line, then closing line. | ~14 |

Total about 112 words, about 52 s (budget 110-125, hard cap 60 s). Beat 6 contains the payoff plus a closing line, for example "Your phone never talks. It only listens." (the script step writes the final wording; closing line must not add a new claim).

## Chapters (pipeline table; Shorts are exempt from the 0:30 rule, and no chapter markers get published)
| # | Chapter | Covers | Sec |
|---|---------|--------|-----|
| 1 | Hook | Owner's 3-beat hook | 15 |
| 2 | Satellites broadcast | Time stamps, phone only listens | 7 |
| 3 | Delay = distance | Arrival time x speed of light | 8 |
| 4 | Circles meet | Three distances fix a spot | 7 |
| 5 | Twist: the clock | Tiny timing error, fourth satellite | 9 |
| 6 | Payoff + close | One-line answer, closing line | 6 |
| | **Total** | | **52** |

## Visual ideas (stickman, ink #222222 on #F7F4EC, one orange #FF7A1A accent = the signal / the key idea, nothing in the bottom 140 px, max ~3 labels, composition inside 9:16)
- Stickman with phone and a crossed-out upward "shout" arrow (the myth).
- Satellite sending expanding orange rings; phone with a little ear drawn on it.
- Simple map with three circles crossing at one orange dot, then a fourth circle snapping them tight.
- A wobbling phone clock beside the label "1 millionth of a second = 300 m".

## Risks / facts to verify
- **Phone is receive-only for GPS**: true for GNSS positioning. Phones do use the mobile network and Wi-Fi for assistance (A-GPS) and to send location to apps, so say "your phone sends nothing to the GPS satellites", not "your phone sends nothing at all".
- **Four satellites**: three for position plus one to solve the phone's clock error (strictly four unknowns: x, y, z and time). Say "at least four". Phones usually see many more.
- **Speed of light**: about 299,792 km/s, so about 300 m per microsecond. Safe to say "about 300 metres in a millionth of a second". Distances are "delay times the speed of light".
- **Circles**: in 3D these are spheres; in a Short we draw circles on a map as a simplification. Narration should say "distances" and not claim "circles".
- **Relativity: left OUT of the main script** to protect the word budget. I am confident of the fact (satellite clocks gain about 38 microseconds per day net: about +45 from weaker gravity, about -7 from speed; uncorrected that is roughly 10 km of drift per day). If the owner wants it, swap it in as a 6-8 word clause inside beat 5 and cut an equal number elsewhere. Note ideas.md lists it as the twist for the 10-minute episode, so keeping it out here leaves it fresh for that longer version.
- **Hook length**: about 14-15 s at 0.85 speed, over the 12 s guideline; flagged for the owner, not changed.
- Claude cannot hear audio; the owner should judge pacing at the voice preview. The script step must count words (110-125) and confirm length with the real voice, because the earlier Ep 3 outline's "125 words = 50 s" was optimistic at 0.85 speed.
