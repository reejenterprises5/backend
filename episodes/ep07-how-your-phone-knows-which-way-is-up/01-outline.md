# Outline: How your phone knows which way is up (10 min)

Read before writing: CLAUDE.md, channel/lessons.md, channel/ideas.md (Ep7 section), channel/hook-examples.md, channel/style-guide.md, channel/voice/wpm.json, skills idea-outline + channel-style, and the previous scripts ep02 and ep06 (final/script.md).

Competition research: UNMEASURED (no vidIQ credits); scores are estimates. Owner: before approving, search YouTube for the exact title and look at the top 10. Known incumbent: Bill Hammack (Engineer Guy), "How a Smartphone Knows Up from Down", 2012. We differ by angle (the floor pushes, free fall reads zero), a short stickman style, real parts on screen and a running gag. If the first page is full of recent million-view stickman videos, switch to "card pays with no battery" (ideas.md #2).

## Title options (all <= 60 chars; not scored, no vidIQ)
1. **Your Phone Can't Feel Gravity (Here's What It Feels)** (52) - recommended: contradicts a belief, promises a reveal.
2. **Why Your Phone Thinks It's Floating When You Drop It** (53) - the dropped-phone hook, most "wait, what?".
3. **How Your Phone Knows Which Way Is Up** (38) - the search-friendly title people actually type; safest for demand.
4. **The Tiny Weight Inside Your Phone That Never Sits Still** (55) - follows our "one thing"; character-led.
5. **Falling Phones Feel Nothing. Here's Why.** (41) - short, mysterious, thumbnail-friendly.

Thumbnail concept (to be clicked): off-white background, a big stickman phone mid-fall with a shocked face, the phone screen showing a tiny astronaut in orange, a huge orange "0" (the sensor reading) beside it, and 3 words max: "FEELS NOTHING?". A small orange weight (Wally) floating inside a cutaway of the phone. One face, one number, one orange spark. Check it still reads at phone-thumbnail size.

## Hook (first ~12 s, 3-beat pattern)
"You've turned your phone sideways your whole life, and watched the screen flip to follow you. But have you ever wondered how it knows which way is up, and why, when you drop it, it acts like it's floating in space? Most people think there's a little compass or a rolling ball inside, but the reality is completely different."
Visual hook (beat every ~4 s): stickman tilts phone, screen flips; phone slips from hand, falls, and an orange "0 g" astronaut pops on the screen; MYTH stamp on "compass" and "ball in a maze"; orange question mark. SFX: whoosh, "oops" slide-whistle, stamp thud.

## The one thing we follow
**Wally the Weight** - a speck of silicon (orange spark) hanging on tiny springs inside the chip. Lazy, hates moving. Every chapter is Wally being pushed, shifted, or (twist) finally left floating.
Running gag (Ep6 had Gerald/the sausage; this is new): Wally is lazy and keeps muttering "I'm not moving unless I'm forced to" (that is inertia). Second gag: a "drops" counter in the corner of the screen: the stickman drops his phone 4 times through the episode (final one lands on a pillow, "drops: 4 - pillow: 1"). Optional cameo from Ep6: the Chip counts Wally's position (owner to decide, see questions).

## Twist (~65%, at about 6:30)
In free fall Wally floats and the sensor reads zero, so a falling phone feels exactly like a phone in space. The chip can't feel gravity at all, it feels the floor pushing on it. (That is also how phones and laptops detect a drop.)

## Payoff
"Your phone doesn't sense gravity. It senses the floor holding it up."

## Chapters and word budget
Voice: Kokoro af_heart 0.85. Words per minute NOT measured for this voice (wpm.json only has am_adam 0.9 = 186 wpm, which sized Ep6 wrong). Assumed 150 wpm speech plus pauses. **Script target: about 1,400 words (range 1,350-1,450) for 10:00 with outro**; re-measure after the voice preview and adjust.

| # | Chapter | Covers | Min | Words | Beat |
|---|---------|--------|-----|-------|------|
| 1 | Hook + meet Wally | 3-beat hook, drop question, introduce Wally and the plan | 0:45 | 105 | 0:00 |
| 2 | A weight on a spring | Myths out (compass, ball); a weight on a spring in a box; tilt shifts it; real chip is smaller than a grain of rice | 1:45 | 245 | 0:45 |
| 3 | Counting the shift | Comb fingers, capacitor gap, charge counting (callback to Ep6's Pip/Chip), three axes | 1:30 | 210 | 2:30 |
| 4 | Why the screen flips | Phone flat on a table still pushes up; software picks the strongest axis; screen rotates; drop 2 | 1:15 | 175 | 4:00 |
| 5 | What does Wally feel? | Setup for the twist: gravity pulls Wally, so what if nothing holds the phone? Elevator/drop teaser, lazy Wally gag | 1:15 | 175 | 5:15 |
| 6 | TWIST: free fall | Phone drops, Wally floats, reads zero; astronaut; "senses the floor"; drop detection, laptop disk parking | 1:30 | 210 | 6:30 |
| 7 | Second twist: the gyroscope | Turning is not "up"; not a spinning wheel but vibrating silicon pushed sideways (Coriolis); spin/rotate games | 1:00 | 140 | 8:00 |
| 8 | Payoff | Wally replay, payoff line, drops counter finale | 0:30 | 70 | 9:00 |
| 9 | Outro | Subscribe, like, comment question, teaser (owner to pick next topic) | 0:30 | 60 | 9:30 |
Total 10:00, about 1,390 words. Chapter 7 can be cut to 0:30 (and the time given to chapter 5) if the script runs long.

## Pictures and animations plan
Rule: every scene has the stickman narrating beside/over the visual. Style for drawn-in-code items: off-white #F7F4EC, ink #222222, one orange #FF7A1A accent. Pictures appear framed (ink-style frame), with a short caption, fade-in, credit line, optional orange highlight box and move, via the new `image` element. Nothing in the bottom 140 px. A new visual beat every 4-6 s.

| Scene idea | Type | What is shown | Source |
|---|---|---|---|
| 1a Hook: tilt, screen flips | ANIMATION+STICKMAN | stickman rotates a phone, screen content turns | drawn in code (screen-rotation anim) |
| 1b Hook: the drop | ANIMATION+STICKMAN | phone falls, "0 g" astronaut on screen, drop counter "1" | drawn in code |
| 1c Myth stamps | STICKMAN | "compass", "ball in a maze" crossed out | drawn |
| 1d Meet Wally | STICKMAN | orange Wally waves, lazy pose | drawn |
| 2a Phone insides | PICTURE+STICKMAN | real packaged motion sensor chip (Kionix KXTF9, 3x3x0.9 mm) from a Motorola Xoom, caption "the real chip, 3 mm wide", orange box on it | Commons `File:Motorola Xoom - Kionix KXTF9-1171.jpg` (verified exists), Raimond Spekking, CC BY-SA 4.0. Backup: drawn-in-code chip on a board with a coin for scale |
| 2b Weight on a spring | ANIMATION | box, Wally on springs; stickman tilts the box and Wally slides to one side; springs stretch | drawn in code (set-piece 1) |
| 2c Tilt = shift, one picture | STICKMAN | three tilt angles, three Wally positions, labels | drawn |
| 2d "Not a ball, not a compass" | PICTURE | MEMS sensors diagram showing accelerometer and gyroscope among phone sensors | Commons `File:Mobile Device Sensors.png` (verified exists), Intel Free Press, CC BY 2.0. Backup: drawn-in-code sensor map of a phone |
| 3a Zoom to the real die | PICTURE+STICKMAN | die photo of an ADXL345 accelerometer chip, caption "the silicon inside, under a microscope" | Commons `File:ADXL345B -126 2495 PHIL.jpg` (verified exists; category "Integrated circuit dies"; Nl21vs7an, CC BY-SA 4.0). NOT yet seen: whether the comb is visible, check on download. Backup: drawn-in-code detailed die with comb fingers |
| 3b Comb capacitor | ANIMATION | fixed comb fingers and a moving comb on Wally; the gap on one side shrinks, other grows; orange charge dots count up and down (set-piece 2) | drawn in code |
| 3c Charge counting callback | ANIMATION+STICKMAN | Ep6's tiny packet counted at the gap; clipboard shows "ten ... eleven" | drawn in code |
| 3d Three axes | ANIMATION | x, y, z axes drawn on the phone, three Wallys one per axis | drawn in code |
| 4a Flat on the table | STICKMAN | phone on table, Wally pushed down, arrow "floor pushes up" | drawn |
| 4b Screen rotation | ANIMATION+STICKMAN | phone turns, Wally slides, software "picks the biggest push", screen rotates (set-piece 3) | drawn in code |
| 4c Phone screen shot-like | PICTURE | phone screen mockup with portrait vs landscape layout of a photo gallery | drawn in code (no real source needed) |
| 4d Drop 2 | STICKMAN | stickman fumbles phone onto a couch, counter "2" | drawn |
| 5a Elevator thought | ANIMATION+STICKMAN | stickman in elevator, cable cut (cartoon), weight floats in a bubble | drawn in code |
| 5b Lazy Wally gag | STICKMAN | Wally on a sofa refusing to move | drawn |
| 5c Sensor board | PICTURE | real motion-sensor breakout (accelerometer + gyroscope chip LSM6DS3 on a board) as "what it looks like on a board" | Commons `File:SparkFun 6DoF-Breakout Gyroscope+Accelerometer LSM6DS3 13339-01.jpg` (title verified, licence/author to confirm at download, SparkFun uploads are usually CC BY or CC BY-SA, reject if not). Backup: drawn board |
| 6a Free fall | ANIMATION+STICKMAN | phone falls, Wally floats in the middle of the box, springs relaxed, readout "0" (set-piece 4, the hero shot, slowed down) | drawn in code |
| 6b Side by side | ANIMATION | two boxes: on the floor (Wally pushed down) vs falling (Wally floats), same readout bar | drawn in code |
| 6c Astronaut | STICKMAN | stickman falls, astronaut in orbit also "falling", both Wally floating | drawn |
| 6d Drop detection | PICTURE+STICKMAN | laptop / phone "free-fall detected" use, caption "so it can protect the disk" | drawn in code (laptop sketch) |
| 6e Payoff sentence | STICKMAN | line in ink, "floor holding it up" in orange | drawn |
| 7a Turning is not up | STICKMAN | spinning stool, stickman holding phone | drawn |
| 7b Coriolis vibrating mass | ANIMATION | mass vibrating left-right; when the chip turns, it is nudged sideways; orange sideways arrow (set-piece 5) | drawn in code |
| 7c Not a spinning wheel | PICTURE | old spinning gyroscope toy crossed out next to the tiny silicon sketch | drawn in code (no verified Commons image) |
| 8 Payoff replay + drops counter | ANIMATION+STICKMAN | Wally replay montage, drop 4 onto a pillow | drawn in code |
| 9 Outro | ANIMATION+STICKMAN | end card: Wally, subscribe taps itself, tilting phone teaser | drawn in code |

Count: 29 scenes; 9 are STICKMAN-only, so 20 of 29 (69%) have a picture or an animation. Real pictures: 4 (chip, die, sensor diagram, board). If Commons downloads fail, every PICTURE row uses its named drawn-in-code backup; the animations are unaffected.

Credits list (verified on the file pages; add to the video description and the on-screen credit line):
- Motorola Xoom - Kionix KXTF9-1171.jpg: Raimond Spekking, CC BY-SA 4.0 (https://upload.wikimedia.org/wikipedia/commons/1/1b/Motorola_Xoom_-_Kionix_KXTF9-1171.jpg)
- ADXL345B -126 2495 PHIL.jpg: Nl21vs7an, CC BY-SA 4.0 (.../commons/8/82/ADXL345B_-126_2495_PHIL.jpg)
- Mobile Device Sensors.png: Intel Free Press, CC BY 2.0 (.../commons/3/37/Mobile_Device_Sensors.png)
- SparkFun LSM6DS3 breakout: author and licence NOT yet checked.
CC BY-SA means the description should carry the credit and licence link; the owner should accept that.

## SFX cue opportunities (about 20)
Phone whoosh/flip; slide-whistle on the drop; stamp thud x2 (myths); Wally yawn; spring boing (tilt); tiny tick per charge dot; ping when the count changes; "drops" counter blip x4; soft thud on couch and pillow; elevator ding; wind rush in free fall; record scratch + 1 s silence at the twist; floaty "wooo" when Wally floats; astronaut radio beep; vibration hum (Coriolis); sideways nudge "bonk"; payoff sting; outro jingle.

## Pacing and jokes plan
- A new visual beat every 4-6 s; no static frame longer than 6 s. Each chapter opens with an animation, not a diagram.
- Gags: Wally's lazy line each chapter ("I'm not moving unless I'm forced to"); the drops counter; "the chip can't see up, it's feeling the floor, like a sleepy cat knowing the bed is there"; the astronaut who is "just falling very fast, very far, very politely".
- Do not reuse Ep6 jokes (glove/sausage/coffee break) or Ep2 jokes (bouncer, paperclip).

## Visual set-pieces (the 5 signature animations)
1. Wally on springs shifts with tilt. 2. Comb fingers: gap shrinks and grows, charge dots count. 3. Screen rotates as the phone turns. 4. Free fall: Wally floats (the hero shot). 5. Coriolis: vibrating mass nudged sideways when turned.

## Risks / facts to verify (fact-check step)
- "A phone feels the floor, not gravity": accelerometers measure proper acceleration (specific force); at rest the reading is 1 g upward. Free fall reads about 0 (in practice a small non-zero value from air drag and noise). Keep "feels like space", avoid "gravity doesn't exist".
- Comb capacitor: say "change in capacitance, read as a change in charge", keep Ep6 consistent.
- Gyroscope: MEMS gyros use a vibrating mass and the Coriolis effect; not all use identical designs. Say "most phones".
- Size claims (3 mm chip, smaller than a rice grain) from the Kionix page: package 3x3x0.9 mm; the moving mass is much smaller, avoid an exact number unless sourced.
- Drop detection claims (laptop disk parking, phone drop-sensing) only as examples, check wording.
- Commons images: confirm the comb is visible in the ADXL345 die photo and the LSM6DS3 licence before use; backups are drawn.
- Voice wpm for af_heart 0.85 is unmeasured; confirm word count after the voice preview.
- Ep6 teaser "Next time, we're finding out how your phone knows which way is up" matches this topic.

## Open questions for the owner
1. Title pick (5 options) and does the thumbnail concept work?
2. Intro: use the channel intro (channel/intro.mp4) or skip like Ep6? Channel name is still empty in brand.json.
3. Voice: Kokoro af_heart 0.85 as the channel default, or am_adam 0.9 like Ep6? (Ask now to avoid a mid-episode switch; the choice changes the word count.)
4. Keep Ep6 characters (the Chip, Pip, Gerald) as cameos, or all new (Wally only)?
5. Accept CC BY-SA credits for the three real photos, or prefer all drawn-in-code pictures?
6. Cut the gyroscope second twist if the script runs long?
7. Next-episode teaser for the outro (candidates: card with no battery, noise-cancelling headphones).

Previous scripts read: ep02, ep06
