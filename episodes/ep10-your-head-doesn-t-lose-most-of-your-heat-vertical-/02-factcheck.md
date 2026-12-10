# Fact-check: Episode 10 "Your Head Doesn't Lose Most of Your Heat" (2026-12-10)

**Summary: 22 claims checked (13 spoken, 9 on screen/title). 1 FIX applied, 2 CHECK for the owner, 19 OK (some simplified).**
- FIX applied in `02-script.md` P4: "Old army cold tests." -> "Old military cold tests." (same word count; total still **110 words**).
- CHECK 1 (#20): babies/small children have a much bigger head share. Recommend the small "(adults)" caption in P2, with no extra spoken words.
- CHECK 2 (#21): the optional "Manual" prop and its "40-45%" caption. Fine as a figure, but show **no year** because the manual's edition/year is not confirmed.
- **`script.json` not regenerated:** this subagent had no shell, so `python3 pipeline/prep_script.py <episode folder>` still has to be run. `script.json` lines 31-32 still say "army".

**Source access:** `www.bmj.com` and `www.livescience.com` are blocked by this session's network allow-list (DNS fail). After two blocked hosts I stopped fetching and used WebSearch excerpts (NPR, EurekAlert/ScienceDaily press release, grough, The Conversation, Cleveland Clinic, CBS, Saga, burn-chart pages). **I did not read the BMJ primary text directly.** Quotes attributed to it come from secondary coverage.

Key sources:
- [S1] Vreeman RC, Carroll AE. "Festive medical myths." BMJ 2008;337:a2769 (blocked: https://www.bmj.com/content/337/bmj.a2769). Repository copy: https://scholarworks.indianapolis.iu.edu/items/e45a2d1f-649b-4140-8445-eed11198c610/full
- [S2] NPR 2008: https://www.npr.org/2008/12/24/98453682/scientists-shed-light-on-festive-medical-myths
- [S3] ScienceDaily / EurekAlert press release: https://www.sciencedaily.com/releases/2008/12/081218051243.htm
- [S4] grough 2008: https://www.grough.co.uk/magazine/2008/12/19/hats-heads-and-heat-medics-debunk-decades-old-myth
- [S5] The Conversation: https://theconversation.com/mondays-medical-myth-you-lose-most-heat-through-your-head-10834
- [S6] Cleveland Clinic: https://health.clevelandclinic.org/body-heat-loss/
- [S7] Live Science (blocked, search excerpt only): https://www.livescience.com/34411-body-heat-loss-head.html
- [S8] Rule of nines, StatPearls/NCBI: https://www.ncbi.nlm.nih.gov/books/NBK513287/ ; paediatric chart (NSW ECAT): https://aci.health.nsw.gov.au/ecat/paediatric/assessment/burn
- [S9] Saga: https://saga.co.uk/magazine/health-and-wellbeing/do-you-lose-heat-through-your-head ; CBS: https://www.cbsnews.com/minnesota/news/gq-body-heat-head

| # | Paragraph | Claim | Verdict | Source | Suggested wording |
|---|-----------|-------|---------|--------|-------------------|
| 1 | Title | "Your Head Doesn't Lose Most of Your Heat" | OK | [S1] [S2] [S5] | Keep |
| 2 | P1 Hook (spoken) | "Wear a hat. Your head loses half your body heat." stated as the myth | OK. A real, common form of the myth. The Army survival manual said 40-45%, and popular versions say "half", "most" or even 80% [S9]. Not a straw man. | [S2] [S5] [S7] [S9] | Keep (myth-first hook unchanged) |
| 3 | P1 Hook (spoken) | "Right? Wrong. It's about a tenth." | OK (simplified). BMJ: the head loses about 7-10% of body heat, in proportion to its share of skin. "About a tenth" sits at the top of that range. | [S1] [S2] [S4] | Keep |
| 4 | P1 on screen | "HALF YOUR HEAT?" + "50%" arrow, then counter 50% -> "ABOUT 1/10" | OK. Shown as the myth (question mark, X stamp), then the reality. | [S2] [S7] | Keep |
| 5 | P2 (spoken) | "Your head is only about a tenth of your skin." | OK for adults (simplified). Rule of nines: adult head (+neck) is about 9% of the body surface. Other estimates put the head alone at about 7%. | [S8] [S9] | Keep (see #20 for babies) |
| 6 | P2 (spoken) | "And heat escapes through all of it." | OK (simplified). BMJ: "any uncovered part of the body loses heat". Clothes slow it, and the visual shows the glow fainter through the coat. (Breathing also loses some heat. Leaving that out is fine.) | [S1] [S2] [S5] | Keep |
| 7 | P2 on screen | "head = 1/10 of your skin", 1 of 10 squares, "Heat leaves ALL your skin" | OK (simplified) | [S8] [S2] | Keep; add "(adults)" (see #20) |
| 8 | P3 (spoken) | "It just feels like more, because your face and head are extra sensitive to cold." | OK (simplified). Coverage of the BMJ review says the face, head and chest are more sensitive to temperature changes, so covering them *feels* like it does more. "Extra sensitive to cold" is a fair plain-English version. (Exact BMJ sentence not seen: primary blocked.) | [S1 via search] [S5] [S6] | Keep |
| 9 | P3 on screen | "FEELS colder ≠ loses more" | OK | [S5] [S6] | Keep |
| 10 | P4 (spoken) | "So where did half come from?" | OK. The figure traces to the 1950s cold tests and a later US Army survival field manual (40-45%). | [S2] [S3] [S7] | Keep |
| 11 | P4 (spoken) | "Old **army** cold tests." | **FIX (applied).** Every source seen calls the 1950s experiment a "military" experiment and does not name a service. "Army" is confirmed only for the later *field manual* that quoted 40-45%. US cold research then also ran in the Air Force's Arctic Aeromedical Laboratory, so "army" for the tests is unconfirmed. | [S2] [S3] [S4] [S7]; Alaska Science Forum (Air Force Arctic Aeromedical Lab): https://www.gi.alaska.edu/alaska-science-forum/lab-developed-arctic-innovations-and-oddities | **"Old military cold tests."** (same 10 words in P4) |
| 12 | P4 on screen | Map pin "1950s cold tests" (no place named) | OK. Leaving the place out is correct: no source names it. | [S4] [S7] | Keep |
| 13 | P5 (spoken) | "in the nineteen-fifties" | OK (secondary). The 1950s date is given by Live Science, grough, Saga and others citing the BMJ review. Not read in the primary text. | [S4] [S7] [S9] | Keep |
| 14 | P5 (spoken) | "people wore warm Arctic suits, but nothing on their heads" | OK. The subjects wore "Arctic survival suits" without hats; the head was "the only part of their bodies left uncovered". | [S2] [S3] [S4] | Keep |
| 15 | P5 (spoken) | "So of course most heat escaped there." | OK. This matches the BMJ framing as quoted in the coverage: "Because it was the only part of their bodies left uncovered, **most** of their heat was lost through their heads." It describes the *test result*, not the manual. The manual's 40-45% is a separate, later figure, so the script does not contradict it. Small note: "half" (hook) and "most" (twist) are both real versions of the claim. | [S3] [S4] [S7] | Keep. Optional, if the owner wants zero tension with "half": "So that's where the heat escaped." (-2 words; already in the trim plan) |
| 16 | P5 on screen | "Suit ON. Hat OFF." / "Of course the head 'won'" / "1950s" stamp | OK | [S2] [S4] | Keep |
| 17 | P6 (spoken) | "A hat still helps, just like gloves do." | OK. BMJ: covering any part helps; it advises keeping all of the body warm, and a hat is not useless. Hands lose heat readily (extremities), so the comparison is fair. | [S1] [S2] [S6] | Keep (owner rule: never "hats are useless") |
| 18 | P6 (spoken) | "Your head isn't special. It's just the part you left bare." | OK. BMJ: "There is nothing special about the head"; heat loss is in proportion to the uncovered area. | [S1] [S2] [S4] | Keep |
| 19 | P6 on screen | "A hat still helps" / "Your head isn't special"; glows shrink as hat and gloves go on | OK | [S1] [S2] | Keep |
| 20 | P1/P2 caveat | "about a tenth" applies to adults. **Babies/young children have a much larger head share:** about 18% (some charts 21% for head + neck) on paediatric burn charts, vs 9% for adults. | **CHECK** | [S8]; Cleveland Clinic on kids and hats: https://health.clevelandclinic.org/why-hats-should-be-mandatory-for-your-kids-in-cold-temperatures | **Recommend:** keep the speech as is ("you" = the viewer). Add the small on-screen caption "(adults)" under "head = 1/10 of your skin" in P2. No extra spoken words. |
| 21 | P4 optional "Manual" prop (outline) | "US ARMY FIELD MANUAL" + "'40-45% from the head'" | **CHECK** (only if the owner chose "Manual"; the outline was approved with defaults, so probably not used). The 40-45% figure and the US Army survival field manual are confirmed by several sources. Its **year/edition is not confirmed**: sources say 1970s, "by 1970", or even 1950s. | [S2] [S7] [S9] | If used: "US ARMY FIELD MANUAL" + "'40-45% from the head'", **no year** |
| 22 | P7 CTA | "If that surprised you, like, comment, and subscribe for more." | OK (no factual claim) | - | Keep |

## Word count after edits
P1 16 + P2 17 + P3 15 + P4 10 + P5 23 + P6 19 + P7 10 = **110 words** (unchanged; the fix is a one-for-one word swap). The myth-first hook is unchanged.

## Not changed / notes for other steps
- `01-outline.md` still says "Old army cold tests" in its tables and defaults (it is a planning document, so it was left untouched as asked).
- `script.json` must be regenerated with `python3 pipeline/prep_script.py <episode folder>`. It still has "army".
