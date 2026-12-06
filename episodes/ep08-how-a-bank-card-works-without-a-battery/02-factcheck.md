# Fact-check: ep08 "Your Bank Card Has No Battery"

Summary: 34 claims checked, 5 fixed in the script (6 line edits), 2 CHECK items for the owner, rest OK / OK (simplified).
prep_script.py after fixes: 32 paragraphs, 1525 words, about 9.8 min narration, no warnings.
Claude cannot hear audio; nothing here concerns audio quality. No approvals recorded.

Sources used (standard web searches; secondary where noted):
- S1 NFC overview, 13.56 MHz, load modulation, inductive coupling: https://en.wikipedia.org/wiki/Near-field_communication ; ST25 NFC guide https://www.st.com/resource/ja/technical_note/dm00190233-st25-nfc-guide-stmicroelectronics.pdf
- S2 EMV cryptogram inputs and bank re-computation: Bond et al., "Chip and Skim" https://arxiv.org/abs/1209.2531 ; IBM z/OS ARQC docs https://www.ibm.com/docs/en/SSLTBW_2.3.0/com.ibm.zos.v2r3.csfb400/EMVTrans.htm
- S3 Pre-play / contactless weaknesses: https://www.cl.cam.ac.uk/~sjm217/papers/ieeesp15beprepared.pdf ; Black Hat EU 2019 https://i.blackhat.com/eu-19/Wednesday/eu-19-Galloway-First-Contact-Vulnerabilities-In-Contactless-Payments-wp.pdf
- S4 Secure element vs HCE: Boston Fed https://www.bostonfed.org/-/media/Documents/PaymentStrategies/understanding-the-role-of-host-card-emulation-in-mobile-wallets-brief-rmay-2016.pdf ; https://arxiv.org/pdf/1904.10623
- S5 Wavelength: own calculation, c / f = 299,792,458 / 13,560,000 = 22.108 m.

| # | Paragraph | Claim | Verdict | Source | Suggested wording |
|---|-----------|-------|---------|--------|-------------------|
| 1 | Terminal hums | Contactless readers run at 13.56 MHz ("thirteen point five six million times a second") | OK | S1 | - |
| 2 | Terminal hums | Terminal has a flat coil under the screen that is on all day | OK (simplified; readers poll when idle or enabled, many only switch on during a sale) | S1 | Optional: "switched on whenever it's ready to take a payment" |
| 3 | Terminal hums | Alternating current in the coil makes an oscillating magnetic field | OK | S1 | - |
| 4 | Terminal hums | Wavelength about twenty-two metres | OK (22.1 m) | S5 | - |
| 5 | Terminal hums | "Not quite" radio waves like Wi-Fi; too big to matter over a few centimetres; works as near-field hum | OK (simplified; 13.56 MHz is technically radio-frequency, but the coupling is near-field inductive, not radiated) | S1 | - |
| 6 | Terminal hums | Wiggling magnets are how power plants make electricity | OK (simplified; plants spin magnets past coils, same induction principle) | general physics | - |
| 7 | Terminal hums | Waving a hand over the terminal is harmless | OK (field is low-power, within exposure limits) | S1 | - |
| 8 | Catching the wiggle | Changing field through a loop pushes electrons round it (induction) | OK | S1 | - |
| 9 | Catching the wiggle | "Paddle in a stream" analogy | OK (simplified; slightly loose, since a paddle is pushed by steady flow while induction needs a changing field. Acceptable because "wiggling field" is stated in the same sentence) | - | - |
| 10 | Catching the wiggle | Induction is behind many electric toothbrush chargers | OK (Oral-B and Philips Sonicare chargers are inductive) | https://en.wikipedia.org/wiki/Inductive_charging | - |
| 11 | Catching the wiggle | Rectifier turns back-and-forth current into one-way current | OK | S1 | - |
| 12 | Catching the wiggle | Capacitor "bucket" fills in a few thousandths of a second, then the chip wakes | OK (simplified; the chip powers up when supply voltage reaches a threshold, and ISO 14443 expects start-up within milliseconds; the bucket picture is a teaching image) | S1 | - |
| 13 | Catching the wiggle | Wireless charging pads work the same way (coil in pad, coil in phone) | OK (simplified; Qi uses lower frequencies, about 100-200 kHz, but is inductive) | https://en.wikipedia.org/wiki/Qi_(standard) | - |
| 14 | Catching the wiggle | Range about four centimetres; field fades very fast with distance | OK. Spec/standard operating range is about 4 cm; near-field strength falls roughly with the cube of distance. Some sources quote up to 10-20 cm for NFC in general | S1 | - |
| 15 | Whispering back | Card replies by switching a load across its coil (load modulation); terminal sees a small change in its own field | OK (simplified; real cards modulate a subcarrier, e.g. 848 kHz, but the idea is accurate) | S1 | - |
| 16 | Whispering back | Swing analogy (kid pushing back makes the swing feel heavier) | OK (a good match for reflected load) | - | - |
| 17 | Whispering back | "The card never really sends anything" | OK (simplified; strictly it still communicates by modulating, which the script explains as tugs) | S1 | - |
| 18 | Twist | Terminal sends amount and a random ("unpredictable") number; card mixes them with a counter that rises each transaction and a secret key that never leaves the chip; out comes a short cryptogram | OK. Real input also includes currency, date, terminal checks, but amount, unpredictable number, transaction counter and secret key are the core | S2 | - |
| 19 | Twist | Bank recomputes the same sum with its own copy of the key; match means the card is genuine | OK (simplified; the issuer derives the card's key from a master key rather than storing a separate copy, but the effect is the same) | S2 | - |
| 20 | Twist | Code is good for exactly one payment; a copied code can't be reused | OK (simplified). Counter and terminal random number make each code unique. Caveat: researchers showed "pre-play" attacks where a badly randomised terminal number lets an attacker pre-collect codes, so "exactly" is slightly strong | S3 | Hedged via item 25 |
| 21 | Twist | "The card never sends a secret number worth stealing" | CHECK. The card does send the card number and expiry date in the clear to a reader (that data alone is generally not enough to pay in shops, but it is readable). The line works if "secret number" means the key, but a sharp viewer may object | S2, S3 | Option: "The card never sends the secret key, and what it does send for the payment is a code that works once." |
| 22 | Twist | Relay attacks exist; contactless is not "unhackable" | OK (relay and pre-play attacks are published; the script hedges correctly) | S3 | - |
| 23 | Twist | Relay attack described as "fake reader passes your tap along to a real terminal far away in real time" | OK (simplified; usually two devices, one near the victim card, one at the shop) | S3 | - |
| 24 | Twist | Lines 88 and 110: chip is powered "a few thousandths of a second" | FIX. Powering up takes milliseconds, but the card stays powered for the whole tap, a few hundred milliseconds (EMV targets under about half a second). | S1 | Applied: "a fraction of a second" in both places (paragraphs 25 and 31) |
| 25 | Twist | "Copying your number and using it later? That doesn't work." | FIX. Too absolute and conflicted with item 21 (the number is readable). | S2, S3 | Applied: "But copying a code and using it later? That is exactly what the design stops." |
| 26 | Limits | "Small taps never ask for a PIN" (also says PIN is sometimes asked after a few taps) | FIX. "never" contradicted the later sentence. | https://en.wikipedia.org/wiki/Contactless_payment | Applied: "rarely ask for a PIN" |
| 27 | Limits | Coffee vs television analogy for limits | OK (simplified). Accurate in spirit: low-value payments skip verification, high-value ones need extra. Note the rule is set by the bank, card scheme and regulator, not the shop; the script already says "the bank's safety rule" | Contactless payment article above | - |
| 28 | Limits | No tap-limit number quoted; limits depend on country and bank | OK (no number appears; confirmed by reading every paragraph) | - | - |
| 29 | Limits | Short range means someone must be "practically touching you" | FIX. Hyperbole; researchers have read cards from further with large antennas. | S1 | Applied: "someone has to be very close to you" |
| 30 | Limits | Blocking the card makes all its codes stop working | OK (simplified; a few offline small payments can be approved before the block reaches terminals, but the issuer declines online) | Contactless payment article | - |
| 31 | Phone | Phone uses the same trick; holds a token that works only on that phone | OK (device-specific token, per EMVCo tokenisation) | S4 | - |
| 32 | Phone | Token "lives inside a secure chip" | FIX. Apple Pay uses a secure element; Google Pay and many Android phones use host card emulation with cloud-managed tokens and limited-use keys, so not always a chip. | S4 | Applied: "lives in a protected part of the phone, often a secure chip" |
| 33 | Phone | Shop sees only token and one-time code; real number stays at the bank | OK (simplified; real number is held by the issuer and token service) | S4 | - |
| 34 | Phone | "Same field, same tugs" for a phone | CHECK (low). Phones have a battery and some use active load modulation, so "no battery" does not hold for the phone side. The episode is about cards, but the phrase "same tugs" is loosely right. | S1, S4 | Option: "Same field, same kind of reply, same code that works once" |

## For the owner
- Item 21: decide whether to reword "never sends a secret number worth stealing" (see suggested wording).
- Item 34: optional rewording of "same tugs" for phones.
- Item 20: note the thief scene shows the general principle; pre-play attacks are covered only as "a few tricks". No action needed unless you want more hedging.

Also check: visual/overlay labels still say "a few centimetres" and "about 4 cm" (consistent with item 14); the 22 m label is correct.

Edits made to `02-script.md`: items 24 (two lines), 25, 26, 29, 32. Word count now 1525 (target about 1515; the 10-word excess is within tolerance).
