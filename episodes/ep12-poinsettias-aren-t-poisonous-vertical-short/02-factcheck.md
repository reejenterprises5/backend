# Fact-check: Episode 12 "Poinsettias Aren't Poisonous" (vertical Short, 2026-12-15)

**Summary: 22 claims checked (13 spoken, 9 title/on screen). 1 FIX applied, 3 CHECK for the owner, 18 OK (some simplified).**
- FIX applied in `02-script.md` P5: "The doctor who wrote it down later admitted it was hearsay." -> "**It was only ever hearsay.**" (-6 words; total **115 -> 109 words**). The P5 visual note was changed to match: the shrugging cartoon doctor was removed, and the "HEARSAY" / "NEVER CONFIRMED" stamp on the story card stays.
- CHECK 1 (#13): whether to bring back the doctor's admission. It rests on one secondary blog (Museum of Hoaxes: Arnold "admitted that the story was just hearsay" to Ohio State researchers in 1970) and one hedged university page ("the author **apparently** later retracted"). Also, Arnold did not "write it down" first: botanist J. F. Rock published it in 1920, and Arnold's book came out in 1944. **Recommend keeping the fix.**
- CHECK 2 (#1): the title "Aren't Poisonous". It is true in the everyday sense (not deadly, no recorded deaths), but the plant is a mild irritant and the ASPCA lists it as "toxic" to pets. **Recommend keeping it**, because the script says the mild effects plainly.
- CHECK 3 (#21): the optional "MEXICO (native home)" pin is now sourced (Kew POWO: native from Mexico to Guatemala). It can be added, but it is not needed. **Recommend leaving it out** (max ~3 labels).
- **`script.json` not regenerated:** this subagent had no shell, so `python3 pipeline/prep_script.py <episode folder>` still has to be run. `script.json` still has the old P5 and 115 words.

**Source access:** WebSearch excerpts only. Fetching hoaxes.org, snopes.com, nybg.org, cfaes.osu.edu and extension.missouri.edu failed (the hosts are outside the session's allowed domains). No network changes were requested.

Key sources:
- [S1] Krenzelok, Jacobsen & Aronis 1996, Am J Emerg Med 14(7):671-4, "Poinsettia exposures have good outcomes... just as we thought": https://pubmed.ncbi.nlm.nih.gov/8906768/ (22,793 poinsettia exposures reported to US poison centers (AAPCC), 1985-1992; no deaths; 92.4% no toxicity; most managed outside a health care facility)
- [S2] Museum of Hoaxes, "The Myth of the Poisonous Poinsettia": https://hoaxes.org/weblog/comments/poisonous_poinsettia (1919 rumour; Rock 1920; Arnold 1944 "Poisonous Plants of Hawaii", reprinted 1968; Arnold "admitted that the story was just hearsay" when Ohio State researchers contacted him in 1970). Search excerpt only.
- [S3] Univ. of Maryland EM, Educational Pearls "Holiday Toxicology": https://em.umaryland.edu/educational_pearls/1937/ (Army officer's two-year-old child in Hawaii; Arnold's book "had no medical basis"; "the author apparently later retracted the conclusion")
- [S4] Ohio State CFAES, "Poinsettia's Poisonous Reputation Persists, Despite Proof to the Contrary": https://cfaes.osu.edu/node/876 (Trinklein: evidence that "the entire story of the child's death was just hearsay"). Search excerpt only.
- [S5] NYBG Science Talk: https://nybg.org/blogs/science-talk/2019/12/dispelling-a-seasonal-myth-the-poinsettia-is-not-a-toxic-plant ; Snopes: https://www.snopes.com/fact-check/poinsetting-it-out/ (the 1919 Hawaii origin; the death was never substantiated)
- [S6] MedlinePlus, "Poinsettia plant exposure": https://medlineplus.gov/ency/article/002885.htm ; Poison Control (poison.org), "Are Poinsettias Poisonous?": https://www.poison.org/articles/poinsettias (mild mouth/stomach irritation, nausea, vomiting; the sap can irritate skin and eyes; "a widely cited death ... was never confirmed")
- [S7] ASPCA, Poinsettia: https://www.aspca.org/pet-care/animal-poison-control/toxic-and-non-toxic-plants/poinsettia (toxic to dogs, cats and horses; irritates the mouth and stomach, sometimes vomiting; "generally over-rated in toxicity")
- [S8] Kew Plants of the World Online, Euphorbia pulcherrima: https://powo.science.kew.org/taxon/urn:lsid:ipni.org:names:30176564-2 (native range: Mexico to Guatemala)

| # | Paragraph | Claim | Verdict | Source | Suggested wording |
|---|-----------|-------|---------|--------|-------------------|
| 1 | Title | "Poinsettias Aren't Poisonous" | **CHECK** (minor). True in the everyday sense: no recorded deaths, and 92.4% of exposures had no toxicity. But the plant is a mild irritant, and the ASPCA lists it as "toxic" (mild) to pets, so a pedant could object. | [S1] [S6] [S7] | **Recommend keeping it** (approved title #1). The script names the mild effects and says "aren't deadly", never "harmless". |
| 2 | P1 (spoken) | "Keep that poinsettia away from the kids. It's deadly poison. Right?" stated as the myth | OK. A widespread belief, which the sources call a myth. | [S5] [S6] | Keep |
| 3 | P1 (spoken) | "It's barely a tummy ache." | OK (simplified). At most mild stomach upset, and most exposures cause no symptoms. | [S1] [S6] | Keep |
| 4 | P1 on screen | "DEADLY POISON?" crossed out with an X -> "A TUMMY ACHE" | OK | [S1] [S6] | Keep |
| 5 | P2 (spoken) | "The scare began with a story from Hawaii in nineteen nineteen" | OK. The sources agree on a 1919 rumour in Hawaii (Rock 1920 says Kauai; Arnold 1944 says Fort Shafter, Oahu), so "Hawaii" is the safe level of detail. | [S2] [S3] [S5] | Keep |
| 6 | P2 (spoken) | "a child died from a poinsettia leaf" (told as the story) | OK. This is how the story was told: an Army officer's two-year-old "died from eating a poinsettia leaf". Rock's 1920 version says "sucking freshly cut stems". The script frames it as a story, so it is fine. | [S2] [S3] | Keep |
| 7 | P2 on screen | Pin "HAWAII" (no island), story card "1919: child dies?", caption "HAWAII, 1919" | OK. The question mark matches the uncertainty, and not naming an island avoids the Kauai/Oahu conflict. | [S2] [S3] | Keep |
| 8 | P3 (spoken) | "poison control centers checked nearly twenty-three thousand cases" | OK. 22,793 poinsettia exposures reported to US poison centers. "Checked" = reviewed the reported cases, which is fine. | [S1] | Keep |
| 9 | P3 (spoken) | "Not one death." | OK. No fatalities. | [S1] | Keep |
| 10 | P3 (spoken) | "Most had no symptoms." | OK (simplified). The study says 92.4% "did not develop any toxicity". "No symptoms" is a fair plain-English version, and "most" understates it if anything. (Not "96%": that is the not-treated-in-a-health-care-facility rate.) | [S1] | Keep |
| 11 | P3 on screen | Counter "22,793 cases", "0 DEATHS", footnote "US poison centers, 1985-1992", leaf tally "all ticked" | OK. The numbers and years match the study. | [S1] | Keep |
| 12 | P4 (spoken) | "Nibble a leaf, and you might get a sore mouth or an upset tummy. The sap can irritate skin." | OK. Mild mouth irritation, nausea and vomiting; the milky sap can cause a skin rash (and eye irritation). | [S6] | Keep |
| 13 | P5 (spoken) | "that death was never confirmed" | OK. Poison Control: "a widely cited death ... was never confirmed". Arnold's account "had no medical basis". | [S6] [S3] [S5] | Keep |
| 14 | P5 (spoken) | "The doctor who wrote it down later admitted it was hearsay." | **FIX (applied).** Two problems. (a) **"Admitted it was hearsay"** has only one secondary blog behind it [S2] (Arnold, contacted by Ohio State researchers in 1970). The university page [S3] hedges with "apparently later retracted", and no primary source was found. (b) **"The doctor who wrote it down"**: the story was first written down by botanist J. F. Rock (1920), not by a doctor. Dr H. L. Arnold repeated it in 1944. That the story was hearsay is well sourced [S4] [S6]. | [S2] [S3] [S4] [S6] | **"It was only ever hearsay."** (-6 words; P5 now 13 words). Keeps the "HEARSAY" stamp. "Rumour" was not used, so it does not repeat P6's "rumour with leaves". **CHECK for the owner:** to restore the doctor detail, a safer sourced version is "A doctor who spread it later reportedly called it hearsay." (10 words), which still rests on [S2]. Not recommended. |
| 15 | P5 on screen | Cartoon doctor with an old book shrugs; stamp "HEARSAY" (or "NEVER CONFIRMED") on the story card | **FIX (applied in the visual note).** The doctor was removed because he stood for the unsourced admission. Both stamps are OK. | [S4] [S6] | Stamp only. "NEVER CONFIRMED" is the safest wording, and "HEARSAY" now matches the speech. |
| 16 | P6 (spoken) | "So poinsettias aren't deadly." | OK. No deaths in 22,793 exposures; experts call the death story unconfirmed. | [S1] [S6] | Keep |
| 17 | P6 (spoken) | "Keep them out of reach, but relax." | OK. Sensible: mild stomach upset in kids, and the ASPCA lists drooling/vomiting in pets. | [S6] [S7] | Keep |
| 18 | P6 (spoken) | "It's a rumour with leaves." | OK (wordplay; the death story is a rumour). "Rumour" may be scored as "rumor" by `check_voice.py` (as with "vapour" in Ep 11), so accept by hand. | [S2] [S5] | Keep |
| 19 | P6 on screen | Plant on a high shelf; "Not deadly. A RUMOUR WITH LEAVES." | OK. The high shelf shows "out of reach" correctly. | [S6] [S7] | Keep |
| 20 | P4 on screen | "Sore mouth / upset tummy", "Sap = itchy skin", no hospital imagery | OK | [S6] | Keep |
| 21 | Optional P2 pin | "MEXICO (native home)" (not spoken, not currently in the script) | **CHECK** (owner's choice). Now sourced: native from Mexico to Guatemala. | [S8] | **Recommend no pin** (keeps the map to ~3 labels). If added, use "MEXICO (native home)" only. |
| 22 | P7 CTA | "If that surprised you, like, comment, and subscribe for more." | OK (no factual claim) | - | Keep |

## Word count after edits
By whitespace split, as in `prep_script.py`: P1 17 + P2 18 + P3 16 + P4 19 + P5 **13** (was 19) + P6 16 + P7 10 = **109 words** (was 115). Under the 115 limit; speech is about 2 s shorter (~46 s predicted). Hook, payoff, "out of reach" and the CTA are unchanged.

## Not changed / notes for other steps
- `script.json` must be regenerated with `python3 pipeline/prep_script.py <episode folder>`.
- The HTML comment in `02-script.md` still says "115 words incl. CTA" and "paragraph texts used exactly as approved". P5 now differs from the approved outline wording, so the owner should see the change at the script gate.
- The outline's trim plan is no longer needed (109 words). If the owner wants ~48 s again, padding is optional, not required.
