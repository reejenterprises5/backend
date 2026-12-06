# Outline: How a bank card works without a battery (10:00 total, DRAFT v2)

Status: DRAFT v2. Owner wants much more character animation (stickman walking up, holding the card, tapping, handing it over) and decided on visual style: keep the flat stickman-on-off-white look for the episode, plus 3-4 richer "story clips" (about 6-10 s each) in the style of two reference Shorts (shaded scene background, big-eyed expressive costumed characters, bold title card with one highlighted word, burned-in caption word, puff-of-smoke beat). The reference look comes from thumbnails only, motion unseen. Everything is code-drawn: no paid credits, no AI-generated art (not approved by the owner). Still waiting for the example video link; sections "Rich story clips", "Wally character sheet" and "Pipeline work list" are new in v2. Word budget unchanged: about 1520 words / 10:00.

Competition research: UNMEASURED (no vidIQ credits); scores are estimates. Demand/gap numbers in channel/ideas.md are not data. Before locking the title, check YouTube search for "how contactless cards work" (count top-10 videos under 2 years old with over 1M views).

Length plan (intro off, outro on): 10:00 = about 588 s of timeline + the 12 s outro clip. Voice af_heart 0.85 at 161 wpm (channel/voice/wpm.json). Target **1520 spoken words** = 566 s of speech + about 22 s of pauses = 588 s. (Ep7: 1430 words gave 556 s and landed at 9:28; this adds 90 words.)

## Title options
1. **Your Bank Card Has No Battery. So Why Does It Work?** (52 chars) - recommended: it is the exact teaser promise from Ep7, plain words, no claim we cannot prove.
2. How Contactless Cards Work With No Battery (41 chars) - the search-friendly version ("contactless" is the term people type).
3. What Powers Your Card When You Tap? (Not a Battery) (51 chars) - the question form, the hook phrased as the title.
(vidIQ `vidiq_score_title` unavailable: not scored.)

## Hook (first 15 s, owner's 3-beat pattern; about 36 words = 13.5 s)
"You've tapped a bank card your whole life, but have you ever wondered what powers it, when there's no battery inside? Most people think there's a tiny hidden battery in there, but the reality is completely different."
Myth named: "a tiny hidden battery" (the second common myth, "it sends your card number by Wi-Fi-style radio", is killed in chapter 2/3).
Immediate follow-up (seconds 14-25, in the first chapter): Wally walks up, taps, the terminal beeps - "A dead-flat piece of plastic just did maths, in under a second." This is the "wait, what?" beat that keeps the viewer.

## The one thing we follow
**Zip, one wiggle of the magnetic field** (a small orange squiggle with a face; the same colour rule as the earlier characters: orange = the thing we follow). Zip is born in the terminal's coil, jumps across the air gap, shakes the electrons in the card's coil (that is the power), then gets slightly squeezed by the card answering (that is the message), and in the twist we see that Zip carries a one-time answer, not a secret number. Narrator = **Wally** (the stickman beside every mechanism animation, per owner request; open question 1 about the name, since Wally was the silicon weight in Ep7).
Honest wording: the reader's field is a steady 13.56 MHz alternating field (13.56 million wiggles a second), not a single pulse; Zip is "one wiggle of it". ideas.md says "one pulse", this fixes it.

## Twist (about 65%, chapter 5)
The card never sends a secret number that could be copied. Each tap the chip works out a **one-time code (cryptogram)** from the amount, a counter and a secret key that never leaves the chip; the bank repeats the sum and checks. A thief who copies your number from the air gets a code that is only good for one payment that already happened. Mini-surprise earlier (about 40%, chapter 4): the card does not "transmit" at all, it just makes the reader's coil feel a little heavier, like a hand on a swing.

## Payoff (answers the hook, one line)
"The card has no battery, because the reader is the battery: it lends the card a few milliseconds of power through thin air, and the card pays you back with a code that works once."
Short spoken version for the ding SFX: "The card has no battery. The reader is the battery."

## Chapters with word budgets (sum 1520 words, timeline sum 9.8 min + 0.2 min outro clip = 10.0)
| # | Chapter | Covers | Words | Min (timeline incl. pauses) |
|---|---------|--------|-------|-----|
| 1 | The card with no battery | Hook, Wally walks up and taps, the battery hunt (X-ray style card picture: only a chip and a wire loop), meet Zip, plan of the journey | 190 | 1.2 |
| 2 | The terminal hums | The reader always sends a magnetic field out of a flat coil, 13.56 million wiggles a second; field lines draw out; why a magnetic field and not "radio" (wavelength 22 m, so the card sits in the near field, like a transformer with air instead of iron); callback to Ep1 (power plants make magnetic fields wiggle) | 220 | 1.4 |
| 3 | Catching the wiggle | Card's coil in the field: induction (changing field pushes electrons around the loop, Faraday); rectifier turns it into steady power, tiny capacitor fills, the chip wakes in a blink; why 4 cm (field fades very fast with distance, so the card must be in the "hum zone"); same trick as wireless charging pads (picture) | 270 | 1.7 |
| 4 | Whispering back | Load modulation: card cannot shout, it flicks a switch across its coil so the reader's coil feels a tiny extra tug (swing analogy); bits = tug/no tug; first questions "which app are you?", the card answers; mini-surprise: the card is quiet, the reader does the listening | 220 | 1.4 |
| 5 | The twist: a code that works once | A copied number is useless: counter + amount + secret key make a one-time cryptogram; bank checks it; skim-copy thief gets yesterday's code; honest limits (relay attacks exist, not "unhackable"); the chip is a tiny computer woken by borrowed power | 300 | 1.9 |
| 6 | Limits and your phone | Why small taps need no PIN and big ones ask (limits differ by country and bank, no single number said); the short range as a safety feature; phone tap-to-pay uses a token (a stand-in number for this phone) plus the same cryptogram, held in a secure chip; lost card and "block it" | 200 | 1.3 |
| 7 | Payoff and sign-off | Replay of Zip's trip in three beats, the payoff line, subscribe, NEW next-episode teaser (narrated sign-off inside the 120 words; the 12 s outro clip follows) | 120 | 0.9 |
| - | Outro clip | channel/outro.mp4, end screen | - | 0.2 (12 s) |

Check: 190+220+270+220+... = 190 + 220 + 270 + 220 + 300 + 200 + 120 = **1520 words**. Minutes 1.2+1.4+1.7+1.4+1.9+1.3+0.9 = 9.8, plus the 12 s outro = 10.0. Twist (mid chapter 5) lands at about 6.3 min of 9.8 = 64%. prep_script.py should confirm 1500-1550 words; if it warns, add or cut in chapter 3 or 6.

## Visual-variety plan per chapter (A = 2D mechanism animation, P = picture, W = Wally set-piece, S = Wally static beside it)
| # | Mix | Beats |
|---|-----|-------|
| 1 | W 60%, P 25%, A 15% | Walk-up and tap (W1), card "X-ray" picture with the loop highlighted (P1), Wally hunts for the battery with a magnifier (W2), Zip appears (A) |
| 2 | A 60%, W 30%, P 10% | Terminal coil draws field lines in rings (A1), Wally holds his hand over the terminal as the field hums (W3), small drawn Ep1 power-plant callback |
| 3 | A 60%, P 20%, W 20% | Card enters field, loop with electrons pushed round (A2), rectifier ratchet + capacitor filling (A3), Wireless-charger picture "same trick" (P2), Wally pulls the card back and forth: lights flicker (W4), range ruler 4 cm (A4) |
| 4 | A 55%, W 45% | Load modulation: two coils, switch flicks, reader's coil "tugged" (A5), swing analogy with Wally pushing a kid on a swing (W5) |
| 5 | A 50%, W 40%, P 10% | Handshake: reader asks, card shows a number-scramble (A6), Wally the thief copies the number and tries it later: bzzt (W6), bank desk repeats the sum (A7) |
| 6 | W 50%, A 30%, P 20% | Tap limits as a "small tap / big tap" shop scene (W7), short-range ruler/bubble (A4 reprise), phone gives token not card number (A8, W8), picture of a terminal/phone tap (P3) |
| 7 | W 60%, A 40% | Replay montage of Zip, final tap, Wally hands us the sign-off |

## Animation set-pieces (action, what moves, rough seconds) - owner's request, character animation first
Tooling note: `stickman` elements have fixed poses (stand, wave, point_left/right, think, cheer, shrug, sit, walk, hold) and move by the `move` tween (waypoints, smooth); a change of pose = swap to the next stickman element at its own `at`/`until`. The `walk` pose swings its legs automatically. The set-pieces need two NEW reusable poses in stickman.py (`reach`: arm out forward holding something at hand height; `tap`: forearm down-forward for tapping), flagged as a capability request below.
| ID | Chapter | Action | What moves | About secs |
|----|---------|--------|------------|-----------|
| W1 | 1 | Wally walks up to a shop counter, pulls out the card, taps it on the terminal, terminal beeps, small green tick | stickman (walk, move tween 2 s) -> reach pose; card element (move to terminal); tick pops | 7 |
| W2 | 1 | Battery hunt: Wally holds a magnifier and a torch over a big card, finds only a chip and a wire loop, shrugs; gag counter "batteries found: 0" | stickman think/shrug; card; magnifier path; counter text | 6 |
| W3 | 2 | Wally waves his hand over the terminal; the field rings pulse out, his hair (three ink strokes) shivers; he is unharmed (nothing felt) | stickman wave; ring circles r_to | 5 |
| W4 | 3 | Wally slides the card slowly toward the terminal; at the edge of the ring a lamp on the card lights (a "chip awake" icon); he pulls it away, it goes dark; ruler "about 4 cm" | stickman reach + card move 3 s; lamp icon | 8 |
| W5 | 4 | Wally pushes a kid on a swing in time; the kid leans back; the push gets heavier when the kid pushes back (swing = reader coil, kid = card) | stickman + swing path (move smooth); orange arrow | 8 |
| W6 | 5 | Wally the thief with a hoodie skims a copied code from the air, runs to another terminal, taps: bzzt, "code already used" stamp; Wally (narrator) pops up beside, shrugs | stickman walk, move 3 s; card/phone copy; stamp | 9 |
| W7 | 6 | Shop scene: small coffee tap, beep; then a huge pile of shopping, the terminal asks for a PIN, Wally types it | stickman x2 (cashier sit pose, customer), PIN dots | 9 |
| W8 | 6 | Wally holds up a phone to the reader, a tiny token-mask badge covers his card number inside the phone | stickman reach, phone element, badge slides over the number | 7 |
| W9 | 7 | Final tap, replay of Zip's trip as three quick scenes, Wally bows | stickman, Zip move along the path | 8 |
Mechanism animations (A = no character needed; Wally appears beside each):
| ID | Chapter | Animation | What moves | Secs |
|----|---------|-----------|------------|------|
| A1 | 2 | Field lines out of the terminal's flat coil, alternating direction | arcs drawn in turn, arrows reverse; Zip rides one wiggle (path) | 8 |
| A2 | 3 | Card's loop sits in the wiggling field; orange dots (electrons) get pushed round and round the loop, label "induction" | dots on a path (repeating move) | 8 |
| A3 | 3 | Rectifier + capacitor: back-and-forth current becomes one-way; the capacitor box fills with orange; chip lamp wakes | dots through diode symbol; fill height; lamp | 8 |
| A4 | 3, 6 | Distance meter: field strength bar shrinks fast as the card moves away (0, 2, 4, 8 cm); beyond 4 cm the chip stays dark | bar r_to, card move | 6 |
| A5 | 4 | Load modulation: card coil with a switch; switch closes, the reader coil's bar dips a tiny bit; pattern of dips = bits; label "load" | switch toggles, small readout wiggle | 9 |
| A6 | 5 | Handshake cartoon: reader sends "amount + random number", card scrambles them with a locked key box, sends back a short code | two bubbles, key stays inside the chip box (the key never moves) | 10 |
| A7 | 5 | Bank desk does the same sum; the two codes match: tick; copied code from yesterday: cross | codes slide, compare, tick/cross | 8 |
| A8 | 6 | Token: the real number stays at the bank; the phone holds only a stand-in (mask); one-time codes as before | number box, mask slides, arrows | 7 |
v2 note: W1 (tap at the counter), W6 (thief) and W8 (phone token) are upgraded to rich story clips RC1, RC2, RC3 below (the flat versions stay as the fallback if the rich build is cut). Rich clips do not add words: they play over the narration of those chapters.

## Rich story clips (3 required, 4th optional; each 6-10 s, code-drawn, over normal narration)
Common recipe: a shaded scene background drawn in code (vertical colour gradient, soft vignette, simple lit props with a darker side, ground shadow under characters, a little bunting or lamp glow), big-eyed expressive characters (Wally with costume piece), a bold title card with ONE highlighted word (orange; the other words ink) that slams in for about 1.2 s, ONE burned-in caption word near the action (not in the bottom 140 px subtitle zone), a puff-of-smoke action beat, 2-3 SFX. Palette: keep ink #222222, off-white #F7F4EC and orange #FF7A1A as the base and allow two muted scene tints (warm cream-yellow and dusk blue-grey) so the clips look richer but still belong to the channel (open question 9).
| ID | Ch | Moment | Scene and action | Title card (highlight) / caption word | Secs | SFX |
|----|----|--------|------------------|----------------------------------------|------|-----|
| RC1 | 1 | The tap at the shop counter (replaces W1) | Cosy corner-shop scene with a striped awning and bunting, shaded counter; Wally in a small cap walks in (walk pose, move 2 s), reaches the card out (reach), taps (tap); terminal beeps; puff of smoke from a very surprised cashier cat (tiny stickman); then big eyes at the camera: "No battery?" | "THE CARD WITH NO **BATTERY**" / "Beep." | 9 | whoosh, tap, beep (NEW), pop |
| RC2 | 3 | Zip crosses the gap and the chip wakes up | Dusk-lit "map view" from above (a drawn street-map grid of the card as a city, no real satellite imagery): little cartoon electron figures stand in the loop; Zip arrives as a wave, they all get shoved into running round the loop, the chip-house lights up (windows glow orange), a small puff of smoke from the capacitor chimney | "FOUR **CENTIMETRES**" / "Zap." | 8 | chargeup (NEW), ding, pop |
| RC3 | 5 | The thief and the one-time code (replaces W6) | Night street with a lamp and brick wall, shaded; costumed thief (hoodie and mask, big eyes) holds up a gadget to Wally's pocket, copies the code, runs to a second terminal, taps, red cross, stamp "USED"; thief puffs into a cloud of smoke; Wally smugly shrugs | "THE ONE-TIME **CODE**" / "Denied." | 10 | scratch, stamp, bzzt, lockclick (NEW) |
| RC4 (optional) | 6 | The phone and the token (replaces W8) | Warm shop scene, Wally holds up a phone, a masked "token" badge hops over the real card number which stays locked in a vault at the bank (shaded building in the background); terminal beeps happily | "THE **TOKEN** TRICK" / "Swap." | 8 | pop, boop, beep |
Total rich-clip time: 27-35 s of the 588 s timeline (about 5-6%). Everything else stays flat stickman-on-off-white. Keep the title card slam to one per clip (not per scene).
Risks: a clear style shift mid-video (mitigated by the same ink outline and the same orange accent, and by placing each clip at a chapter's emotional peak), the title card must not sit over the subtitle zone (y 880-1010) except where the check allows it, shaded art must be eyeballed in a contact sheet; the extra load is in build time, not in words.

## Wally character sheet (more character, v2)
- Role: narrator and the viewer's stand-in, a small-time "battery detective" who is convinced the card must hide a battery and keeps being wrong, cheerfully. Not the thing we follow (that is Zip).
- Personality: confident, dramatic, slightly smug when right, loses his cool for exactly one second when surprised, then recovers with a shrug. Speaks plainly to the viewer ("you").
- Look: ink stickman, bigger round eyes in the rich clips, a small ink cap/detective hat in chapter 1 (props change per scene: cap, magnifier, hoodie for the thief only). Orange stays reserved for Zip and the key idea.
- Running gag (kept): counter top-right "batteries found: 0", visible from chapter 1 to the payoff, flashes and stays 0 each time Wally checks a place (card, terminal, phone). Payoff beat: the counter turns into "reader found: 1". Catchphrase (spoken at most twice, new line, not from Ep6/7): "Suspicious." (said about the empty card, then said ironically about the one-time code at the twist).
- Poses/expressions to add to pipeline/stickman.py (reusable): 1) `reach` (arm out forward holding something at hand height), 2) `tap` (forearm down-forward, small down-press), 3) `surprised` (big round eyes, mouth O, arms up a little; mood exists, add the pose and wide eyes), 4) `smug` (half-closed eyes, side smirk, one arm on hip), 5) `shrug` (pose exists; add eyebrows + mouth variant so the shrug has a face). Also `big_eyes: true` face style for the rich clips (white eyes with pupils and highlight dot).
- Where used: chapter 1 (suspicious, magnifier), chapter 3 (surprised at the capacitor), chapter 4 (swing push, smug), chapter 5 (smug shrug at the thief), chapter 6 (surprised at the PIN, then relieved), chapter 7 (bow).

## Pipeline work list and honest build-time estimates (extra work for the visuals step; estimates, not measured)
| Item | What | Est. |
|------|------|------|
| P1 | stickman.py poses reach, tap, surprised, smug, shrug-with-face, `big_eyes` face + 3 prop elements (cap, hoodie, apron) + tests | 45-60 min |
| P2 | new element `scene_bg` (gradient, vignette, shaded props, ground shadow, bunting/lamp presets: shop, night street, dusk map) | 45-60 min |
| P3 | new elements `title_card` (bold title with one highlighted word, slam-in) and `caption_word` (burned-in word with pop) + `smoke` (puff of 3-5 circles that grow and fade); layout check knows their boxes and the subtitle zone | 30-45 min |
| P4 | build the 3 (4) rich clips as scenes in scenes.json (draw, tune, contact sheet, fix) | 60-80 min for 3; +20 min for RC4 |
| P5 | 4 new SFX in make_sfx.py (beep, chargeup, warble, lockclick) + preview | 15-20 min |
| P6 | Extra render time: rich scenes have more drawn layers; per-scene cache keeps re-renders to the changed scene | +5-10 min per full render |
Total extra over a normal Ep7-style visuals step: about 2.5-3.5 h (3 clips about 2-3 h as the owner expects, plus pose and SFX work), if no step stalls. First run risk: ask to be told if the rich look takes longer than 1.5 h for one clip, then drop RC4 and keep the flat W-versions. Run `fetch_images.py` right after the script gate; one heavy job at a time through heavy.sh.

Per-chapter visual mix update (v2): chapter 1 = RC1 (9 s) + flat W2 + picture P1/P2; chapter 3 = RC2 (8 s) + mechanism A2/A3 + picture of the charger; chapter 5 = RC3 (10 s) + A6/A7; chapter 6 = RC4 (8 s, optional) + W7 + A8; chapters 2, 4, 7 stay flat (mechanism animations with Wally beside them). Share of time: flat stickman and mechanisms about 80%, pictures about 12%, rich clips about 6%.

Total set-piece time about 65 s of character action + 56 s of mechanism = about 2 min of the 9.8 are set-pieces; the rest are shorter static beats with a new visual every 5-8 s. Wally appears in every scene (open question 2: owner wants him as the narrator beside mechanisms).
Estimated scenes: about 36-40, similar to Ep7.

## Pictures (Wikimedia Commons, credits on screen; Commons API search worked from this session, downloads NOT verified)
Every picture has a code-drawn fallback; run `fetch_images.py` right after the script gate and pre-approve upload.wikimedia.org and commons.wikimedia.org at this outline gate (lessons Ep7).
1. **File:Contactless Payment Card opened to show RF antenna.jpg** - CC BY-SA 4.0, author AmarinderBrar (own work; chip not visible). Chapter 1/3: the "wire loop that is the whole power system". Caption: "A real card, opened: the antenna loop". Fallback: drawn card with loop and chip.
2. **File:Australia Bank Paypass Card.png** - CC0 (no credit required, still credit "Kahhoek, CC0"), a semi-transparent card where the antenna and chip show. Chapter 1 (the battery hunt). Fallback: drawn.
3. **File:Samsung EP-P1300 wireless charger internals.jpg** - CC BY 4.0, 4300streetcar: the flat coil in a Qi charger, chapter 3 "same trick as wireless charging pads". Fallback: drawn spiral coil.
4. **File:NFC Pay terminal, Alipay.jpg** (CC BY-SA 4.0, HualinXMN) or **File:Tappr Card Reader NFC.jpg** (CC BY-SA 4.0, SteveMccabe45) or **File:Betaalpas en logo contactloos betalen - 8966256089.jpg** (CC BY-SA 2.0, ING Nederland, shows the contactless symbol): chapter 2/6 "a real terminal". Pick after eyeballing. Fallback: drawn terminal.
Not found as searches (API returned errors for these queries): a Faraday portrait/induction-ring picture; draw Faraday in code or skip. Not used: the MTA "OMNY" photos (CC BY 2.0) are options if a station gate is wanted. Licences verified through the Commons API (extmetadata) today, file pages not read in full.

## SFX plan (target 19 cues; names from channel/sfx/ unless marked NEW)
Existing: tap, pop, boop, bzzt, boing, plop, scratch, whoosh, ding, blip, slidewhistle, wind, hum, sproing, thud, fwump, stamp.
NEW candidates for `make_sfx.py` (owner allowed adding freely in Ep7; append at the END of EFFECTS): `beep` (terminal approval: two quick 2.7 kHz tones, 0.3 s), `chargeup` (rising whine 0.8 s, capacitor filling), `warble` (fast flutter 0.5 s, load modulation), `lockclick` (0.15 s metal click, key box shut).
| Ch | Cues |
|----|------|
| 1 | whoosh (Wally walks in), tap (card on terminal), beep NEW (approved), scratch (the battery search finds nothing), pop (Zip appears) |
| 2 | hum (field on, under 2 s, gain -3), blip x1 (ring pulses), boop (Wally's hair shivers, light) |
| 3 | blip (electrons start), chargeup NEW (capacitor fills), ding (chip wakes), bzzt (card pulled away, dark), whoosh (wireless charger cut-in) |
| 4 | sproing (swing pushes back), warble NEW (load modulation), blip x2 (bits) |
| 5 | scratch (the twist), lockclick NEW (key stays in the chip), stamp ("USED" on thief's code), bzzt (thief rejected), ding (bank match) |
| 6 | beep (coffee tap), thud (big shop pile drops), pop (token badge), boop (PIN accepted) |
| 7 | ding (payoff), tap (final tap), pop (outro bit) |
Count: 5+3+5+3+5+4+3 = 28 candidate cues, the script should choose about 19 (about 2-3 per chapter) so it does not get busy; keep long ones (hum) under speech with gain -3. Claude cannot hear audio: the 4 new effects need the owner's ears.

## Next-episode teaser (propose; owner decides; brand.json teaser is still the Ep7-era line pointing at THIS episode)
Recommended: **"Next time: how can adding sound make things quieter?"** (noise-cancelling headphones, ideas.md rank 2; one-thing = a sound wave and its upside-down twin; twist = works best on steady drones, badly on a clap). Alternative: "Next time: how does a lens the size of a grain of rice focus, and cancel your shaky hands?" (phone camera focus, rank 3, ties to Ep7 gyroscope). Must update `channel/brand.json` `teaser` once approved; final_check fails an Ep7-era teaser that no longer fits.

## Facts verified (web search today) and hedges for the fact-checker
- Carrier 13.56 MHz; ISO/IEC 14443 "proximity" cards work at about 4 cm or less from the reader antenna ([Wikipedia ISO/IEC 14443](https://en.wikipedia.org/wiki/ISO/IEC_14443), [Analog Devices NFC overview](https://www.analog.com/en/resources/app-notes/secure-microcontrollers-nfc-overview.html)). The exact EMV operating volume is in EMVCo specs; we say "a few centimetres, about four".
- Passive cards take their power from the reader's field; the card answers by load modulation, a much weaker signal than the reader's ([Analog Devices](https://www.analog.com/en/resources/app-notes/secure-microcontrollers-nfc-overview.html)). Type B subcarrier 847.5 kHz (not said in the script).
- Per-transaction cryptogram: card computes a cryptogram over transaction data using a session key derived from the card key and the application transaction counter (ATC); the issuer regenerates and compares ([AWS Payment Cryptography docs on ARQC](https://docs.aws.amazon.com/payment-cryptography/latest/userguide/use-cases-issuers.generalfunctions.arqc.html)). Hedge: a copied number alone cannot make a valid cryptogram, but a cloned chip with the key could, and research found weaknesses in some unpredictable-number/ATC handling (pre-play attacks) ([Black Hat paper](https://i.blackhat.com/eu-19/Wednesday/eu-19-Galloway-First-Contact-Vulnerabilities-In-Contactless-Payments-wp.pdf), [EMV Break, Fix, Verify](https://arxiv.org/pdf/2006.08249)). Script: "useless for paying later" for a copied number, NOT "unhackable"; mention that relay attacks exist (a fake reader far away relays your tap).
- Phones: wallets store a device-specific token (Apple: Device Account Number, in the Secure Element) and each payment includes a one-time cryptogram ([Apple Platform Security](https://support.apple.com/guide/security/secc1f57e189/web), [Google Pay help](https://support.google.com/pay/merchants/answer/7151299?hl=en)). Hedge: Android implementations vary by phone.
- Limits: do NOT quote one number. UK: the fixed 100 pound cap and cumulative limit stopped being mandatory on 19 March 2026; banks set their own, most kept 100 for now, and phone wallets do not use the old cap ([Which?](https://www.which.co.uk/news/article/contactless-100-cap-ending-how-to-protect-yourself-from-fraud-aziUi3d0QZTq), [MoneySavingExpert](https://blog.moneysavingexpert.com/news/2026/03/contactless-card-payment-limit)). US/EU limits were not found in my search: say "limits depend on your country and bank, and sometimes the card asks for a PIN after a few taps".
- Wavelength at 13.56 MHz is 22 m (c/f), so at a few centimetres we are in the near field, magnetic coupling: my own calculation, the fact-checker should recompute.
- Antenna photo facts: the loop traces the card edge and the whole card area is antenna; cut the loop and the card goes dead ([Lumafield CT article](https://lumafield.com/article/inside-a-contactless-credit-card), [arXiv 1507.06427](https://arxiv.org/pdf/1507.06427)).
- Say "bank card", "contactless" for the cards; NFC for phones (same radio, a mode of it).
- Do NOT claim: cards are unhackable; the card's chip is "always on" (it is only awake in the field); the field harms anything; metal blocking is perfect (RFID wallets: only say a thick metal sleeve blocks the field, skip brands).

## Risks
- Chapter 3 is the densest (induction + rectifier + capacitor): keep to one idea per beat, the "swing" analogy for load modulation reused for induction would blur, so use a "spinning paddle in a stream" analogy for induction in a separate sentence.
- The cryptogram twist is abstract: show the key box that never leaves the chip (A6), use "scrambled with a secret" and avoid "ARQC/ATC/hash".
- Wally name collision: Wally was the silicon weight in Ep7 (orange). Owner wants him as the narrator beside mechanisms; Zip takes the orange "following" role in this outline.
- Character animation: new poses (reach, tap) must be added to pipeline/stickman.py; the tween tooling already supports walks and card motions.
- Length: 1520 words must be verified by prep_script.py; Ep7 undershot by 32 s.
- Commons downloads can fail (Ep7: 429s, proxy 403); fallbacks drawn in code are planned for all four pictures.
- Final-QA reminder: Claude cannot hear audio, so voice, SFX and mix are the owner's to judge.

## Open owner questions
1. Narrator name and role: Wally as the narrator stickman who stands beside every mechanism (this outline), with the followed "thing" a new orange character Zip (one wiggle of the field). Or keep Wally as the thing followed (a "wiggle" with a face) and call the narrator unnamed? Please say which.
2. Example video link: please send it before the script gate; it may change the set-piece list (W1-W9) and the pictures-vs-animation split.
3. Title: pick 1, 2 or 3 (recommended: 1).
4. Next-episode teaser: noise-cancelling (recommended) or camera focus; I will write the pick into channel/brand.json after approval.
5. OK to add 4 new SFX (beep, chargeup, warble, lockclick) and 2 new stickman poses (reach, tap)?
6. OK to pre-approve network hosts upload.wikimedia.org and commons.wikimedia.org so picture downloads do not stall the visuals step, and fall back to drawn art if they fail?
7. Intro off, outro on, voice af_heart 0.85: keep as in Ep7 (assumed).
9. Rich clips: OK to add two muted scene tints (warm cream-yellow, dusk blue-grey) to the base ink/off-white/orange palette inside the 3-4 rich clips only? OK that the "satellite map" in RC2 is a code-drawn street map, not a real satellite photo? Skip RC4 if time runs long?
10. Wally gag and catchphrase: keep "batteries found: 0" turning into "reader found: 1" at the payoff, plus the line "Suspicious."?
8. Channel name and thumbnail choice (still empty since Ep6/Ep7): decide at the final watch.

Previous scripts read: ep02, ep06, ep07 (episodes/*/final/script.md; hooks, jokes and analogies not repeated: no bouncer/high-five (Ep2), no glove/sausage/Chip clipboard/"Pip hops" (Ep6), no "I'm not moving unless I'm forced to"/drops counter/Wally as silicon weight (Ep7). New running gag: "batteries found: 0".)
