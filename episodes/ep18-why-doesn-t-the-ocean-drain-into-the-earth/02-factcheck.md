# Fact-check: Why Doesn't the Ocean Drain Into the Earth? (Short)

**12 claims: 9 OK, 1 fixed, 2 for the owner (CHECK).**

**How the sources were read:** no source page could be opened. All seven tried (Michigan, Springer, WashU, NOAA, WHOI, Copernicus, J-STAGE) were blocked by this session's network settings. Everything below rests on search-result extracts, some quoting the abstract or text. Items marked (memory) had no source found.

| # | Paragraph | Claim | Verdict | Source | Suggested wording |
|---|-----------|-------|---------|--------|-------------------|
| 1 | Line 2 | "Most people think the seafloor is sealed tight" | CHECK (note only) | No survey found; this is a hook, not a measured fact | None. The owner's required hook form, not changed |
| 2 | Line 2 | The seafloor is not sealed | OK | [NOAA][1] | - |
| 3 | Line 3 | It has cracks and water soaks in | OK | [NOAA][1]: seawater percolates down through fissures in the ocean crust | - |
| 4 | Line 4 | Heavy rock squeezes cracks shut deeper down | CHECK (true, but only part of the cause) | [Core tests, 2018][2]; [Hole 504B][3]; [crack-filling study][4] | Optional: "Deeper down, pressure and minerals seal most cracks, and any gaps left are already full." See below |
| 5 | Line 4 | Remaining gaps are already full | OK | [Johnson and Pruis 2003][5]: fluid in the upper ocean crust is nearly 2% of the volume of all seawater; [GSA 2005][6] calls this crust the largest aquifer on Earth | - |
| 6 | Line 5 | Near underwater volcanoes, hot rock sends water back into the sea | OK (simplified) | [NOAA][1]: seawater heated by magma re-emerges at vents; [AMNH][7]: vents sit on the flanks of underwater volcanoes | - ("blasts" is lively, but fine) |
| 7 | Line 6 | The ocean really is leaking | OK (simplified) | [Cerpa 2022][8]; [van Keken 2011][9] | - (true of water going in; the net balance is unsettled) |
| 8 | Line 6 | Sinking plates carry water down, locked in rock | OK | [van Keken 2011][9]: "bound H2O", carried mainly in the gabbro and peridotite | - |
| 9 | Line 7 | Even if none came back, less than a hair's width a year | OK (our calculation) | Flux: [Cerpa 2022][8]; area: [NOAA][10]; hair: [BioNumbers][11] | - Keep "even if none came back" |
| 10 | Line 8 | Much of the water comes back | OK (disputed amount) | [Bekaert 2021][12]; [van Keken 2011][9]; against: [Cai 2018][13] | - Never "most", "all" or "balanced" |
| 11 | Line 8 | It comes back "through volcanoes" | **FIX, applied** | [Bekaert 2021][12] | "But much comes back, some through volcanoes." |
| 12 | Line 8 | Not a drain, a slow loop | OK (simplified) | [Cerpa 2022][8]: fairly stable sea level; [Karlsen 2019][14]: a drop of up to 130 m over about 230 million years is possible | - |

## Line 4: is it a fair reason?
Yes, as a simplification. Water needs open, connected, empty space to drain into, and deep rock offers very little.
- At Hole 504B, permeability fell from about 10^-13 to 10^-14 m2 in the top 150 m to 10^-17 m2 or lower below 550 m.
- Lab tests on ocean basalt show permeability falling as pressure rises. The same authors say pressure alone does not fully explain the real measurements, and suggest minerals filling the pores also matter.
- So "squeezes" is true but incomplete. The optional wording adds one word (about 55.1 s, so one word must go elsewhere) and moves the "SQUEEZED" label off its trigger word. Left for the owner.

## Line 7: recalculation
Water going in: 15-20 x 10^8 Tg per million years = 1.5-2.0 billion tonnes a year = about 1.5-2.0 km3. Ocean area: 361.9 million km2.

| Case | Drop per year | Typical hair (60-80 micrometers) is thicker by |
|---|---|---|
| Cerpa low, 1.5 km3 | 4.1 micrometers | 14-19 times |
| Cerpa high, 2.0 km3 | 5.5 micrometers | 11-14 times |
| Stress test: three times the high value | 16.6 micrometers | 3.6-4.8 times |

The factor of three is Wiens's suggestion if other old, cold plates are as wet as the Mariana one. Even that case stays just under the finest hair in the commonly quoted range (17 micrometers). The flux is water bound in minerals; loose pore water, mostly squeezed out early (memory), is not included.

## Line 8: where the water goes
- **Volcanoes:** about 40% of subducted water returns to the surface at arcs (Bekaert). One search extract also mentioned an earlier estimate of 18-26%, which a second search could not confirm.
- **Before the volcanoes (forearc):** perhaps another 25% (Bekaert).
- **Deep:** about one third passes 240 km (van Keken); roughly 10-23% in Cerpa's model, from 2.0-3.5 out of 15-20.
- **Against:** Cai found over four times more water entering at the Mariana Trench than earlier estimates. A Nature commentary says input greatly exceeds volcanic output. Wiens calls the volcano figures "probably very uncertain".

The old line, "But much of it does, through volcanoes", credited volcanoes with the whole return. The manager's version, "But much of it comes back through volcanoes", has the same problem. The new line is clearer, still seven words, and keeps the "volcanoes" trigger word.

## Length
127 words, 720 characters, about 54.7 s: 49.5 s of speech at 154 words a minute plus 5.25 s of gaps. Worked out by hand with the `prep_script.py` formula; it matches the tool's earlier 54.7 s for the same word count.

**Still to do:** this agent had no shell, so `prep_script.py` was NOT re-run and `script.json` still holds the old line 8. Run `python3 pipeline/prep_script.py episodes/ep18-why-doesn-t-the-ocean-drain-into-the-earth` before recording.

[1]: https://oceanservice.noaa.gov/facts/vents.html
[2]: https://www.jstage.jst.go.jp/article/jmps/113/5/113_180411/_article
[3]: https://digitalcommons.unl.edu/usgsstaffpub/406
[4]: https://www.whoi.edu/cms/files/2008GC002085_51732.pdf
[5]: https://people.nwra.com/resumes/pruis/JohnsonPruis_EPSL_2003.pdf
[6]: https://gsa.confex.com/gsa/2005AM/webprogram/Paper93691.html
[7]: https://www.amnh.org/learn-teach/curriculum-collections/deep-sea-vents/hydrothermal-vent-formation
[8]: https://hal-insu.archives-ouvertes.fr/insu-03690270
[9]: https://deepblue.lib.umich.edu/items/b02d22a9-f28e-4cc7-8cc1-f0f3a9b22779/full
[10]: https://oceanexplorer.noaa.gov/?p=1879
[11]: https://bionumbers.hms.harvard.edu/bionumber.aspx?id=114258
[12]: https://insu.hal.science/insu-03590064v1/document
[13]: https://source.washu.edu/2018/11/seismic-study-reveals-huge-amount-of-water-dragged-into-earths-interior/
[14]: https://duo.uio.no/handle/10852/73922
