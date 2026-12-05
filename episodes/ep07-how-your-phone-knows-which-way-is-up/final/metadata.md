# Title options
(vidIQ not used, no credits; no scores. Ranked by judgement. All are true to the video: the chip measures the push, not gravity, and reads (nearly) zero in free fall.)
1. Your Phone Can't Feel Gravity (Here's What It Feels)   (52 chars, OWNER-APPROVED, the episode title; contradicts a belief and promises a reveal that the payoff delivers: "it senses the floor holding it up")
2. Why Your Phone Thinks It's Floating When You Drop It   (52, the dropped-phone hook; pairs best with thumbnail B)
3. Your Phone Thinks It's in Space When You Drop It   (48, shorter, punchier version of 2; matches the first line of the video)
4. Falling Phones Feel Nothing. Here's Why.   (40, short and mysterious; pairs best with thumbnail A)
5. How Your Phone Knows Which Way Is Up   (36, the plain search title people actually type; safest for search demand, weakest for clicks)

Pairing note: title 1 + thumbnail A or B both work, because neither thumbnail repeats the title words ("gravity" is in the title, "0 / FEELS NOTHING?" or "IN SPACE?" on the image). Avoid title 4 with thumbnail A (both say "feel nothing").

# Thumbnail
Two variants, drawn in code with PIL (no AI images, no paid tools), 1280x720, channel colours only (off-white #F7F4EC, ink #222222, one orange #FF7A1A accent). Bottom-right corner left empty for YouTube's duration badge. Regenerate with `python3 final/thumbnail_src.py`.

## A - final/thumbnail-a.png
Concept (refined from the outline): a big phone character with a shocked face (wide eyes, raised brows, "O" mouth) tumbling mid-fall with flailing stick arms and legs and speed lines above it; beside it a giant orange "0", the sensor reading.
Text on thumbnail: "FEELS NOTHING?" (plus the orange "0")
Why it works: one face, one number, one question. The orange "0" is the only colour and is the first thing the eye lands on; "a falling phone feels nothing?" is a "wait, what?" that only the video answers. Reads clearly at 160x90 (checked by shrinking it once).

## B - final/thumbnail-b.png
Concept: a shocked stickman has just let go of his phone (hands up, "oops" marks); the phone tumbles mid-air and its black screen shows an orange astronaut floating among small stars.
Text on thumbnail: "IN SPACE?"
Why it works: tells a tiny story at a glance (drop -> phone floats like an astronaut) and is the episode's opening line ("why a dropped phone thinks it's in space"). The black screen gives the strongest contrast on the channel's pale background, so it may stand out more in a busy feed. Reads at 160x90.

Changes from the outline concept: the "tiny astronaut on the screen" and the "Wally cutaway" were too small to read at thumbnail size, so they were split: A keeps the shocked falling phone + giant "0"; B makes the astronaut big and drops the "0". Neither uses Wally (he would be an unexplained orange dot to a new viewer).
Recommendation: test A vs B with YouTube's "Test & compare" if the owner has it; otherwise start with A (closest to the approved concept and the title's promise).

# Description
Drop your phone, and for a split second it thinks it's floating in space. That's because your phone can't feel gravity at all. So what does it feel?

Follow Wally the Weight, a speck of silicon on tiny springs inside your phone, who refuses to move unless he's forced to.

In this video you'll learn:
- Why it isn't a compass or a rolling ball that tells your phone which way is up
- How a chip smaller than a grain of rice measures a tiny sag with combs of silicon fingers
- Why your screen flips when you lie on your side in bed
- Why a falling phone reads zero, just like an astronaut (the twist)
- How some laptops used that zero to protect their hard drives mid-fall
- Bonus: how the gyroscope, a speck that never sits still, knows when you spin your phone

Chapters:
(PLACEHOLDER - timestamps are TBD. Replace this whole block with final/chapters.txt EXACTLY once the video is assembled. Do not publish with these lines; YouTube needs the first chapter at 0:00 and real times.)
TBD The phone that thinks it's in space
TBD A weight on a spring
TBD Counting the shift
TBD Why the screen flips
TBD What does Wally feel?
TBD The twist: free fall
TBD Second twist: the gyroscope
TBD Payoff
TBD Outro

Sources:
- Accelerometers read about 1 g at rest and zero in free fall: https://en.wikipedia.org/wiki/Accelerometer
- The accelerometer measures proper acceleration, not gravity (Penn State PHYS 211): https://oer.hax.psu.edu/lul29/sites/phys211/the-accelerometer
- What is microgravity? (NASA): https://www.nasa.gov/learning-resources/for-kids-and-students/what-is-microgravity-grades-5-8/
- MEMS capacitive accelerometer design (proof mass, comb fingers): https://pmc.ncbi.nlm.nih.gov/articles/PMC11434136/
- Screen rotation on Android (Android Developers Blog): https://android-developers.googleblog.com/2010/09/one-screen-turn-deserves-another.html
- Apparent weight in a lift (JoVE / OpenStax): https://www.jove.com/science-education/14695/apparent-weight
- Laptop free-fall protection (Apple Sudden Motion Sensor): https://support.apple.com/en-us/HT201666
- Linux kernel, disk shock protection: https://www.kernel.org/doc/html/v5.8/admin-guide/laptops/disk-shock-protection.html
- Vibrating (Coriolis) MEMS gyroscopes (Purdue ME274): https://www.purdue.edu/freeform/me274/coriolis-vibrational-gyroscope
- Gyroscope drive frequencies, MPU-6050 datasheet: https://alliance.seas.upenn.edu/~medesign/wiki/uploads/Guides/MPU6050_datasheet.pdf
- Gyro-based video stabilisation (Stanford): https://graphics.stanford.edu/papers/stabilization/
(Full claim-by-claim list in 02-factcheck.md.)

Picture credits:
- "Motorola Xoom - Kionix KXTF9-1171.jpg" © Raimond Spekking / CC BY-SA 4.0 (via Wikimedia Commons)
  File: https://commons.wikimedia.org/wiki/File:Motorola_Xoom_-_Kionix_KXTF9-1171.jpg
  Licence: https://creativecommons.org/licenses/by-sa/4.0/
- "ADXL345B -126 2495 PHIL.jpg" by Nl21vs7an, CC BY-SA 4.0
  File: https://commons.wikimedia.org/wiki/File:ADXL345B_-126_2495_PHIL.jpg
  Licence: https://creativecommons.org/licenses/by-sa/4.0/
- "Mobile Device Sensors.png" by Intel Free Press, CC BY 2.0
  File: https://commons.wikimedia.org/wiki/File:Mobile_Device_Sensors.png
  Licence: https://creativecommons.org/licenses/by/2.0/
- "SparkFun 6DoF-Breakout Gyroscope+Accelerometer LSM6DS3 13339-01.jpg" by SparkFun, CC BY 2.0
  File: https://commons.wikimedia.org/wiki/File:SparkFun_6DoF-Breakout_Gyroscope%2BAccelerometer_LSM6DS3_13339-01.jpg
  Licence: https://creativecommons.org/licenses/by/2.0/
Sound effects and illustrations: made by the channel.
(Reconcile note: work/images/credits.json did not exist yet when this was written - see "Open items" below.)

Next episode: your bank card has no battery. So what powers it when you tap?

# Tags
how does my phone know which way is up, phone accelerometer explained, how accelerometers work, MEMS accelerometer, why does my phone screen rotate, screen rotation explained, can your phone feel gravity, free fall zero g, why astronauts float, proper acceleration, phone gyroscope explained, Coriolis effect gyroscope, how phones work, physics explained, stickman explainer

# Pinned comment draft
Wally the Weight only moves when he's forced to, so he's had a rough life with me: 4 drops in one video. What's the strangest place YOU have ever dropped your phone? (Bonus question: does your screen flip on you in bed too?) Next time: your bank card has no battery, so what powers it when you tap?

# Open items for the owner
- Pick thumbnail A or B (or test both). Claude viewed both images, including once at 160x90, but cannot judge click appeal beyond that.
- Title: approved option 1 is kept first; options 2-5 are alternatives only.
- Chapters are placeholders (TBD) until final/chapters.txt exists after assembly.
- Picture credits are not yet reconciled: when this was written, work/images/ held only list.json (the same 4 titles) and no credits.json, and no picture had been downloaded. Before publishing, check credits.json against the list above. If any picture ended up drawn instead, remove its credit line.
- The channel name is still empty in channel/brand.json; nothing in this file names the channel.
