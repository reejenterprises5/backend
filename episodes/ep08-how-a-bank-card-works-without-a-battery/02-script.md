# Your Bank Card Has No Battery. So Why Does It Work?

<!-- Format notes: one Visual line per paragraph; beats, set-piece IDs (W/A/P/RC from 01-outline.md) and SFX all live on that line. SFX names from channel/sfx/ (tap, pop, boop, bzzt, boing, plop, scratch, whoosh, ding, blip, sproing, thud, stamp, hum) plus NEW ones for make_sfx.py: beep, chargeup, warble, lockclick. SFX words never appear in narration. Nothing in the bottom 140 px. Max 3 labels per frame. Orange #FF7A1A = Zip and the key idea only. -->
<!-- Running gag: counter top-right "batteries found: 0" from chapter 1 to the payoff, where it turns into "reader found: 1". Catchphrase "Suspicious." used exactly twice (ch.1 about the empty card, ch.5 ironic about the one-time code). -->
<!-- Fact-check hedges: 13.56 MHz and 22 m wavelength (c/f, recompute); about 4 cm range; load modulation; cryptogram from amount + counter + secret key; relay attacks exist (not "unhackable"); phone token held in a secure chip (implementations vary); no single tap-limit number. Intro OFF, outro clip ON. Teaser matches channel/brand.json. -->

## The card with no battery
You've tapped a bank card your whole life, but have you ever wondered what powers it, when there's no battery inside? Most people think there's a tiny hidden battery in there, but the reality is completely different.
Visual: [RC1 rich clip, part 1] Cosy corner-shop scene with striped awning and bunting; bold title card "THE CARD WITH NO BATTERY" with BATTERY highlighted in orange, slamming in for about 1.2 s (kept above the subtitle zone). Wally in a small cap walks in from the left (walk pose, move 2 s), counter top-right appears: "batteries found: 0". SFX: whoosh as Wally walks in.

Watch this. I'm Wally, and I'm about to pay for a coffee. One tap, one beep, and a flat piece of plastic just did maths in under a second, with not one drop of power of its own.
Visual: [RC1 rich clip, part 2] Wally reaches the card out (reach pose) and taps it on the terminal (tap pose); the terminal beeps, a small green tick pops; a very surprised cashier cat puffs a cloud of smoke; caption word "Beep." near the action; then Wally's big eyes turn to the camera. SFX: tap on the touch, beep (NEW) on approval, pop on the smoke puff.

That doesn't add up, so I'm turning detective. A battery has to be in here somewhere, so out come my magnifier and my torch. And I find nothing. Just a tiny chip, and a thin loop of wire running round the edge of the card. Batteries found: zero. Suspicious.
Visual: [W2 + picture P1/P2] A big drawn card fills the frame as an X-ray style picture (Commons photo of a card opened to show the antenna, credit on screen, drawn fallback ready); Wally in his cap sweeps a magnifier and torch across it, an orange outline traces the wire loop and a box marks the chip; the counter flashes and stays "batteries found: 0"; Wally shrugs with a face. SFX: scratch when the search finds nothing.

So if there's no battery, where does the power come from? To find out, we're going to follow one tiny thing. Meet Zip. Zip is one single wiggle of a magnetic field, and this is the story of Zip's trip, from the terminal to your card, and back again.
Visual: [ANIMATION + Wally beside] Orange squiggle with two dot eyes and a face, labelled "Zip", pops in above the terminal and bounces once; a dotted orange path draws from the terminal to the card and back, with two small labels "terminal" and "card". Wally points at Zip with a pen-wave. SFX: pop when Zip appears.

By the end, you'll know why your card never needs charging, why a thief can't reuse what he steals, and why the terminal is really the battery. So let's start where Zip starts, inside the terminal.
Visual: [STICKMAN] Wally, a cheerful pose, on the left; three quick ink icons slide in on the right in turn: a crossed-out charging plug, a hooded thief with a "no" mark, a terminal box that gets an orange glow. SFX: blip on each icon.
Pause: 1.4

## The terminal hums
Every contactless terminal has a flat coil of wire hiding under its screen, and it's switched on all day long. Electricity runs round that coil, first one way, then the other, thirteen point five six million times every second. That makes a magnetic field that wiggles right along with it.
Visual: [A1 mechanism] A cutaway of the terminal with a flat spiral coil; arrows on the coil reverse direction again and again; arcs of field lines draw out in rings around it and flip with each reversal; label "13.56 million wiggles a second". Zip rides one wiggle along an arc. Wally stands beside, watching. SFX: hum (gain -3, under two seconds) when the field switches on.

Ever held two magnets close and felt them push? That invisible push is a magnetic field. This one just never stays still. It breathes in and out, in rings around the coil, and Zip is one of those wiggles, born right here.
Visual: [A1 mechanism continued] Two small drawn magnets push apart in a thought bubble, then the view returns to the coil; ring circles pulse outward (r_to tween), each one briefly orange as it passes; Zip is born in the centre with a pop and rides the outermost ring. SFX: blip as each ring pulses.

You might think the terminal shoots out radio waves, like a Wi-Fi router. Not quite. At this speed, a real radio wave would be about twenty-two metres long, far too big to matter over a few centimetres. Up close, it's less like a message, and more like a hum you can only feel when you're right next to it.
Visual: [STICKMAN + A] Beat 1: a Wi-Fi symbol stamped with a cross. Beat 2: a long wavy line stretches across the frame labelled "22 metres", next to a tiny card and a small bracket labelled "a few centimetres". Beat 3: the long wave fades and only the small rings around the terminal remain, with Wally leaning his ear toward them. SFX: stamp on the cross.

Is it dangerous? I'm waving my hand right over it, and I feel nothing at all, though my three hair strokes look a bit nervous. And we've met this trick before, in the very first episode: wiggling magnets are exactly how power plants make electricity. Same idea, much smaller.
Visual: [W3 + callback] Wally waves his hand above the terminal while the field rings pulse out; his three ink hair strokes shiver and he stays calm, a small green tick over him; a tiny drawn power-plant callback picture slides in at the right corner then slides out. SFX: boop on the hair shiver.
Pause: 1.4

## Catching the wiggle
Now Zip leaps across the gap. Inside your card, that thin loop of wire is waiting, and it works a bit like a paddle in a stream. When a wiggling field sweeps through the loop, it pushes the electrons in the wire round and round. That push is called induction, and it's the same trick behind many electric toothbrush chargers.
Visual: [RC2 rich clip, part 1] Dusk blue-grey scene, a drawn street-map grid seen from above: the card's loop is a city ring road with cartoon electron figures standing in it; title card "FOUR CENTIMETRES" with CENTIMETRES highlighted in orange; Zip arrives as a wave across the gap and shoves the electron figures into running round the loop; label "induction". SFX: whoosh as Zip crosses, blip as the electrons start.

So the wire fills with a tiny back-and-forth current. But a chip can't run on that, it needs steady power in one direction. So a little one-way gate, called a rectifier, flips the backward half around, and now all the current runs the same way.
Visual: [A3 mechanism, part 1] Orange dots zig-zag along a wire, hit a diode symbol drawn as a one-way gate; the dots going the wrong way flip around and all continue to the right; label "one-way gate". Wally the detective stands beside it, pointing. SFX: blip as the dots flip.

Next, that current fills a tiny store called a capacitor, a bit like a bucket under a dripping tap. After a few thousandths of a second, the bucket is full, and the chip wakes up. Zap. A chip with no battery, running on borrowed power, for just long enough to finish the job.
Visual: [RC2 rich clip, part 2 + A3] The chip-house on the map lights up, its windows glowing orange, and a small puff of smoke comes out of the capacitor chimney; the capacitor box fills with orange; caption word "Zap." near the chip; Wally looks surprised, big round eyes. SFX: chargeup (NEW) while the bucket fills, ding when the chip wakes, pop on the smoke puff.

This is exactly how wireless charging pads work, too. A flat coil in the pad, a flat coil in the phone, and a field in between. The only difference is that your card needs a whisper of power, and a phone needs a lot.
Visual: [PICTURE P3 + Wally] Commons photo of the flat coil inside a wireless charger in an ink frame with credit, caption "Same trick: a coil in a charger" (drawn spiral coil fallback ready); Wally points at it; a small phone-on-pad icon slides in. SFX: whoosh as the picture cuts in.

And this is why you must hold the card close. The field fades incredibly fast with distance. At about four centimetres, there's barely enough left to wake the chip. Slide my card in, and it lights up. Pull it away, and it goes dark. No field, no power, no beep.
Visual: [W4 + A4] Wally slides the card slowly toward the terminal; at the edge of the ring a lamp icon on the card lights up; he pulls the card back and the lamp goes dark; a field-strength bar shrinks fast over a ruler marked 0, 2, 4, 8 cm, label "about 4 cm". SFX: ding when the lamp lights, bzzt when it goes dark.
Pause: 1.4

## Whispering back
Now the chip is awake, but it has a problem. With no battery, it can't shout. It can't even whisper on its own. So how does it talk back to the terminal? Surprisingly, it never talks at all.
Visual: [STICKMAN] Wally holds the card up with a speech bubble containing a tiny "...", the card has a closed mouth and an empty speech bubble; a dotted orange line leads back to Zip waiting at the terminal. Wally shrugs, now with a face. SFX: boop when the empty bubble appears.

It cheats, in a very clever way. The card flicks a tiny switch across its own coil. Each time it flicks, the card pulls a little more energy from the field, and the terminal's coil feels a tiny extra tug. It's Zip getting a gentle squeeze, so gentle that no one would ever notice, except the terminal.
Visual: [A5 mechanism] Two coils face to face, the card coil with a small switch that toggles open and closed; when it closes, the reader coil's strength bar dips a tiny bit and Zip gets squeezed flat for an instant; label "load". SFX: warble (NEW) as the switch toggles.

Think of pushing a kid on a swing. If the kid just sits there, the swing is easy to push. If the kid pushes back, you feel it in your arms right away. The terminal is you, and the card is the kid.
Visual: [W5 set-piece] Wally pushes a kid on a swing in time; the kid leans back and the push gets heavier, with a small orange arrow showing the tug; Wally looks smug when he feels it. Labels "terminal" on Wally and "card" on the kid. SFX: sproing when the swing is pushed back.

Tug, no tug. Tug, tug, no tug. That pattern is a code, and the code is the card's message. The terminal asks, which payment app are you? And the card answers, with a row of tiny tugs. The card never really sends anything. It just changes how heavy it feels.
Visual: [A5 mechanism, bits] A row of small bars along a timeline: tall for no tug, a dip for a tug, reading as a bit pattern; a speech bubble "which app are you?" goes from terminal to card, and a tug pattern comes back; Wally taps the dips with his finger. SFX: blip on each bit, two quick ones.

Which means the terminal does the powering, the asking and the listening, and the card just quietly flicks a switch. If you had to pick which one is the battery, you'd already be getting warm.
Visual: [STICKMAN] Wally with a thinking pose; three ink labels appear in turn on the terminal: "powers", "asks", "listens"; a small orange glow pulses on the terminal. The counter top-right still reads "batteries found: 0". SFX: boop on each label.
Pause: 1.4

## The twist: a code that works once
So far, so good. But here's a question that should be bothering you. If the card sends your number through the air, couldn't someone copy it as you walk past? Here's the twist. The card never sends its secret key, and nothing it does send is worth replaying. What it sends instead is far cleverer, and far harder to cheat.
Visual: [STICKMAN + A] Wally in the pocket scene: a tiny hooded figure far back in the crowd points a gadget; a big question mark; then the question mark gets crossed by an orange stroke and the words "no secret number" slam in. Wally says it with big surprised eyes. SFX: scratch on the twist.

Each time you tap, the terminal sends the amount and a random number. Inside the chip, the card mixes those with a counter that goes up by one every time, and a secret key that never leaves the chip. Out comes a short code, scrambled so thoroughly that nobody can work backwards to the key. And that code is good for exactly one payment.
Visual: [A6 mechanism] Reader bubble "amount + random number" goes to the card; inside the chip box a locked key-box stays fixed (the key never moves); a scrambler mixes amount, random number and a counter that ticks up; a short code leaves in a speech bubble; label "one-time code". SFX: lockclick (NEW) when the key box shuts.

The bank gets the code and does the very same sum, with its own copy of the very same key. If the two answers match, the payment goes through. A match means only your real card could have made it, because only your card and your bank know that secret key.
Visual: [A7 mechanism] A bank desk with its own scrambler and the same key box; the same inputs go in; two code slips slide side by side, compare, and a green tick lands between them; label "match". SFX: ding on the match.

Now watch a thief. He copies the code from the air, runs to another shop and taps. Denied. That code was already used, and a new payment needs a brand new one. All he stole was yesterday's answer. A code that works once? Suspicious. At least, if you're a thief.
Visual: [RC3 rich clip] Night street with a lamp and brick wall, shaded; title card "THE ONE-TIME CODE" with CODE highlighted in orange; a costumed thief (hoodie, mask, big eyes) holds a gadget to Wally's pocket, copies the code, runs to a second terminal (walk, move 3 s) and taps; red cross, a stamp "USED" slams on the code; caption word "Denied."; the thief puffs into a cloud of smoke; Wally shrugs smugly. SFX: scratch on the copy, stamp on "USED", bzzt on the rejection.

Now I won't tell you cards are unhackable, because nothing is. Researchers have found a few tricks over the years, like a relay attack, where a fake reader passes your tap along to a real terminal far away, in real time. But copying a code and using it later? That is exactly what the design stops.
Visual: [STICKMAN + A] Two terminals far apart with a long dotted line between them and a small clock icon on it, label "relay attack"; Wally holds up a hand with a "not magic" shrug; then a small card icon is stamped with "copy it later: no". SFX: thud when the stamp lands.

All of that happens inside a tiny computer, smaller than your fingernail, that switches on for a fraction of a second, powered by nothing but Zip. And it even works out the sum before you've stopped smiling at the cashier.
Visual: [STICKMAN + P] A magnified box of the chip with a tiny drawn face, the lamp icon flickering on; Zip hops in from the left and the chip's face grins; Wally in the corner gives a thumbs-up. The counter reads "batteries found: 0". SFX: blip as the chip wakes.
Pause: 1.4

## Limits and your phone
You've probably noticed that small taps rarely ask for a PIN, but a big shopping trip sometimes does. That's the bank's safety rule. Small payments are quick, and large ones get an extra check, a little like a shop that waves through a coffee but looks twice at a television. The limits depend on your country and your bank, and sometimes the card asks for a PIN after a few taps in a row, just to check it's really you.
Visual: [W7 set-piece] Shop scene: a cashier on a stool and a customer; a small coffee tap, beep, tick; then a huge pile of shopping drops on the counter, the terminal asks for a PIN, Wally types dots and looks surprised and then relieved. SFX: beep (NEW) on the coffee tap, thud when the pile drops, boop when the PIN is accepted.

The short range helps, too. Because the card only wakes up within about four centimetres, someone has to be very close to you just to ask it a question. And if you ever lose the card, you can block it, and every code it could ever make stops working.
Visual: [A4 reprise + Wally] A small bubble drawn round Wally's card labelled "about 4 cm", a person standing far outside it, shrugging; then a big "BLOCKED" stamp comes down on a drawn card. SFX: stamp on "BLOCKED".

What about your phone? When you tap a phone, it uses the same trick, with one change. It doesn't hold your real card number. It holds a stand-in called a token, which works only on that phone and lives in a protected part of the phone, often a secure chip.
Visual: [RC4 rich clip, optional; fallback W8 + A8] Warm shop scene: Wally holds up a phone to the reader; title card "THE TOKEN TRICK" with TOKEN highlighted in orange; a masked token badge hops over the real card number, which stays locked in a vault at the bank in the background; the terminal beeps happily; caption word "Swap." SFX: pop when the badge hops, beep (NEW) on approval.

So the shop sees only the token and a one-time code, and your real number stays safe at the bank. Same field, same tugs, same code that works once, just wearing a different hat, with an extra disguise on top.
Visual: [A8 mechanism] The real number box stays at the bank on the right; a stand-in mask box sits in the phone on the left; arrows show the token and a one-time code going to the terminal, the real number never moving; label "token". SFX: boop as the mask lands.
Pause: 1.4

## The payoff
Let's replay Zip's trip. Born in the terminal's coil as one wiggle of the field. Then jumping the gap, shaking the electrons in your card, and waking the chip. Then squeezed ever so slightly, as the card tugs back its one-time answer. Three steps, in one blink.
Visual: [W9 replay montage] Three quick scenes in a row: Zip born in the coil, Zip crossing the gap with electrons shoved round, Zip squeezed by the tug; each beat has a number "one", "two", "three" in ink; Wally in cap watches from the corner. SFX: whoosh between scenes, blip on each number.

So that's the answer. The card has no battery, because the reader is the battery. It lends the card a fraction of a second of power through thin air, and the card pays you back with a code that works once.
Visual: [W9 final tap] Wally taps the card on the terminal one last time; the counter top-right flips from "batteries found: 0" to "reader found: 1" with an orange highlight, the terminal lights up orange, and Zip does a little bow beside Wally. SFX: tap on the touch, ding on the counter flip.

If you enjoyed that, a subscribe would make my day. Next time: how can adding sound make things quieter?
Visual: [STICKMAN] Wally waves goodbye in front of a drawn pair of headphones; a small speaker icon next to a mirror-image wave that cancels the first into a flat line, with the closing text "Next time: how can adding sound make things quieter?" ending before the 12 s outro clip begins. SFX: pop on the headphones.
