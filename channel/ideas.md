# Episode ideas backlog

Maintained by `trend-scout`. Ranked; top = next. Last research: 2026-12-04 (for Episode 7).

**Data caveat:** vidIQ has no credits, so only generic web search was used. It returns no YouTube view counts, upload dates or search volumes. Every Demand and Gap score below is an ESTIMATE from topic knowledge, not a measurement, unless marked [M] (a fact actually seen in a search result). Before the owner locks a pick, check YouTube search for the exact title: count videos in the top 10 that are under 2 years old, over 1M views, and in a similar short stickman style. Competition research is unmeasured.

Already made (do not repeat): electricity to your house (Ep 1), how batteries work (Ep 2), how a touchscreen knows where you tapped (Ep 6, DONE).

| Rank | Working title | Hook question | One thing to follow | Scores (C/D/G/F/E) | Evidence |
|------|---------------|---------------|---------------------|--------------------|----------|
| 1 | How your phone knows which way is up | When you drop your phone, why does it think it is floating in space? | one tiny weight on a tiny spring inside the chip | 5/4/3/5/5 | [M] Main incumbent: Bill Hammack (Engineer Guy) "How a Smartphone Knows Up from Down", 2012, covered by Make, Gizmodo, Hackaday, PhoneArena (about 14 years old; views not obtainable). [M] Many written explainers (ScienceABC, Gizmodo, SlashGear, web.dev). Estimate: high demand (phone-rotate, "why does my screen flip" queries), gap moderate: old incumbent, no known short stickman version. Direct continuation of Ep 6 (phone internals) and the Ep 6 teaser. |
| 2 | How a card pays with no battery (tap to pay / wireless charging) | Your bank card has no battery. So what powers it when you tap? | one pulse of magnetic field jumping across the air gap | 5/4/3/5/5 | Estimate only; not searched on YouTube. Wireless charging search returned thin explainers [M] (only a Pixel 5 teardown mention). Natural sequel to Ep 1 (electricity) and Ep 2 (batteries): "electricity with no wire". Check competition for "how contactless cards work" before locking. |
| 3 | How noise-cancelling headphones work | How can adding sound make things quieter? | one sound wave and its upside-down twin | 5/4/3/5/5 | Carried from the last run. [M] Many text explainers; the only video result then was on Dailymotion. Estimate: moderate coverage. Strong "wait, why?" hook. Less "phone" than Ep 6-7, so a good Ep 8 for variety. |
| 4 | How a smoke detector works | Why does your smoke detector go off for toast but stay quiet for a small smoky fire? | one ion crossing a tiny air gap | 4/3/4/5/5 | Carried over. Estimate only. Myth: "it sees smoke like a camera". Reality: smoke blocks a current (ionisation) or scatters light (photoelectric). Fact-check needed (varies by country). |
| 5 | How your phone knows where you are (GPS) | Your phone never tells the satellites where it is. So who works it out? | one radio signal travelling from a satellite | 5/5/1/4/5 | [M] Search found only written explainers and privacy notes: GPS satellites only transmit, they do not receive anything from your phone. Estimate: very high demand, very crowded (many large channels). Strong twist (clocks and relativity) but needs a very sharp angle. Not recommended for Ep 7. |
| 6 | Why your phone compass wants a figure 8 | Why does your phone ask you to wave it in a figure 8? | one arrow of Earth's magnetic field | 4/3/4/4/5 | [M] Search found patents and developer forums only (figure 8 lets software separate Earth's field from local interference), no real explainer. Estimate: gap likely large, demand lower. Better as a second half or bonus segment of #1, or a short. |
| 7 | How a fridge makes things cold | Does your fridge make cold, or does it move something else? | a packet of heat riding in the refrigerant | 4/4/2/5/5 | [M] Many explainers exist (counts and views not obtainable). Likely crowded; needs the "cold doesn't exist" angle. |
| 8 | How a microwave heats food | Why does the middle stay cold while the edge burns? | one water molecule being flipped | 4/5/2/5/5 | Estimate only. High demand, likely crowded. |
| - | How QR codes work | - | - | 3/4/1/4/5 | [M] Veritasium's QR video exists. Skip: strong incumbent. |

## Is "how your phone knows which way is up" a good Ep 7?
Yes, as the recommended pick, but only with a sharper angle than the plain title. The plain "up from down" story is already told well by Engineer Guy (2012) and many written pages, so a flat version would be a weak entry.

**Sharp angle:** the phone cannot feel "up". It feels the floor pushing on it. Inside the chip a tiny weight hangs on tiny springs; gravity (or the floor holding the phone up) pulls it a little to one side, and the chip reads the shift as a change in electric charge (the same charge-counting idea as Ep 6). Twist (about 65%): when you drop the phone, the weight floats and the sensor reads zero, so a falling phone feels exactly like a phone in space. That is how phones detect a drop. Payoff: "Your phone doesn't sense gravity. It senses the floor holding it up." Second twist if length allows: the gyroscope in a phone is not a spinning wheel but a tiny vibrating piece of silicon that gets pushed sideways when you turn (Coriolis effect). Check both in the fact-check step.

**One thing to follow:** the tiny weight (the "spark" in orange). It is tiny, visible as a drawing, and the whole story is what it does.

**Fit:** very high (weight, spring, phone turning, floor, falling phone).

## Top 3

**1. Phone knows which way is up.** Follow the tiny weight. Hook beat: "You've rotated your phone your whole life..., but have you ever wondered how it knows? Most people think there is a compass or a little ball inside, but the reality is completely different." Build: weight on a spring, shifts with tilt, shift becomes a charge change, screen rotates. Twist: freefall reads zero. Payoff as above. Keep it away from a long gyroscope lecture.

**2. Card pays with no battery.** Follow one pulse of magnetic field. The reader sends a field, a tiny coil in the card catches it and turns it into just enough power to answer. Twist: the card is powered by the reader, so it works only within a few centimetres, which is a security feature. Same principle powers wireless charging, tying back to Ep 1 and Ep 2. Verify numbers and the NFC terminology in the fact-check step.

**3. Noise-cancelling headphones.** Follow one sound wave and its upside-down twin. Microphone listens, chip builds the inverse, the two cancel. Twist: it works best on steady drones (planes, engines) and badly on sudden sounds. Very visual with waves.

## Recommendation for Episode 7
Pick #1 (phone knows which way is up) with the "dropped phone thinks it is floating" hook, subject to a 5-minute manual YouTube search for the exact title. If the first page is full of recent million-view stickman-style videos, switch to #2 (card with no battery). #2 and #3 are the next episodes in either case.

## Ep 6 teaser line
Current text: "Next time, we're finding out how your phone knows which way is up." It matches the recommended topic, so keep it. If the owner wants a stronger tease before posting, a one-line swap is possible: "Next time: what does your phone feel when you drop it?" That would need that one line re-voiced and the outro re-assembled, so only change it if Ep 6 has not been posted yet and the owner cares. Record the decision in `channel/brand.json` (teaser text).

## Notes for next run
- Re-run with vidIQ when credits exist (keyword_research for volume and competition, outliers for small-channel breakouts).
- Comment-question source (`channel/analytics/comments-*.md`) is empty so far (the analytics folder has no files).
- Episode folders present: ep02 and ep06 only; numbering gap ep03-05 noted in lessons.
- Voice length reminder (Ep 6 lesson): size the script by words per minute of the active voice (af_heart 0.85 is the channel default).
