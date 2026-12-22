# Ep17 fact-check: "Why Are There No Stars in Space Photos?"

**Summary: 14 items checked. 0 FIX (script unchanged). 11 OK (some simplified). 3 CHECK for the owner (#1, #8, #13).**

Script unchanged: 8 spoken lines, 127 words, about 54.4 s in the existing `script.json`. `prep_script.py` was not re-run: nothing changed, and this session had no shell. By reading, every `word:<text>` trigger matches a word in its own line.

**How each source was checked:** [page] = I opened the page (read through a fetch tool that returns extracts, so quotes are short). [search] = I only saw a search-result summary.

**Network:** nasa.gov and commons.wikimedia.org opened normally this time. These did not resolve: planetary.org, asc-csa.gc.ca, npr.org, scientificamerican.com, astronomy.com, physics.bgsu.edu, en.wikipedia.org, earthobservatory.nasa.gov, research.google, support.google.com. petapixel.com was not tried. NASA's Apollo "Photographing Stars" page returned 404.

| # | Paragraph | Claim | Verdict | Source | Suggested wording |
|---|-----------|-------|---------|--------|-------------------|
| 1 | L1 (and title) | Space photos have a black sky "with no stars" | CHECK | True of Apollo surface photos and most shots of sunlit objects, but not of all space photos: the line 6 photo shows stars. The Planetary Society's own title says "in **most** space images" ([article](https://www.planetary.org/articles/why-are-there-no-stars) [search]) | Owner decides. Same word count: "You've seen **Moon** photos your whole life..." Fits the Apollo picture, but moves away from the title's "space photos". Keeping it is a normal Shorts simplification |
| 2 | L2 | "Most people think stars should be there" | OK (simplified) | No survey found; "most" is not a measured figure | Optional, same count: "Many people think..." |
| 3 | L2 | "some say that proves the photos are fake" | OK | A known Moon-hoax argument: [Moon Hoax Debunked](https://www.moonhoaxdebunked.com/2017/07/166.html), [Discovery](https://discovery.com/science/apollo-50th-anniversary/why-aren-t-there-stars-in-the-moon-landing-photos-) [both search] | Keep. Neutral wording |
| 4 | L3 | A star's light is "tiny" beside the sunlit Moon | OK | My calculation from standard magnitudes: the full Moon (about -12.7) is roughly 30,000 times brighter than Sirius (about -1.5), the brightest night star. NASA's caption calls stars "typically too faint to see when imaging the Moon" ([NASA](https://nasa.gov/news-release/nasas-artemis-ii-crew-beams-official-moon-flyby-photos-to-earth) [page]) | Keep |
| 5 | L4 | Camera "blinks for a split second, set for the bright Moon" | OK | NASA's Apollo Lunar Surface Journal: photos outside the lunar module were taken at **1/250 s** at f/5.6, f/8 or f/11, except some polarization pictures at 1/125 s ([ALSJ](https://www.nasa.gov/wp-content/uploads/static/history/alsj/alsj-stars.html) [search; page gave 404]) | Keep. Keep "BLINK" on screen, since I could not open the page behind 1/250 s |
| 6 | L4 | "Too short for faint starlight" | OK (simplified) | Planetary Society: Apollo exposures were too short to detect stars ([article](https://www.planetary.org/articles/why-are-there-no-stars) [search]). Lens opening and film speed matter too. Venus, a planet, does appear in some Apollo 14 and 16 frames (ALSJ [search]) | Keep. "Faint" makes it fair |
| 7 | L5 | "Your phone does it too" (same exposure effect) | OK (simplified) | Smartphones without special modes often record only the very brightest stars and planets [search summary; exact article not confirmed]. The link to a bright light setting the exposure is my inference | Keep |
| 8 | L5 | "near a street light, stars vanish" (stated as always) | CHECK | Fair for an ordinary snapshot. Night modes use long exposures and can catch bright stars ([Google](https://research.google/blog/astrophotography-with-night-sight-on-pixel-phones/) [search]). Glare and light pollution also hide stars, not only exposure. No source found tests this exact case | Owner decides. Same word count and both triggers kept: "Your phone does it too: near **street lights, stars can vanish**." I lean toward this one |
| 9 | L6 | April 2026; the Moon hid the Sun from the Artemis II crew | OK | NASA: "this image shows the Moon fully eclipsing the Sun", taken 6 April 2026, nearly 54 minutes of totality ([release](https://nasa.gov/news-release/nasas-artemis-ii-crew-beams-official-moon-flyby-photos-to-earth), [image page](https://www.nasa.gov/image-detail/amf-art002e009301/) [both page]). NASA also says it was an eclipse "only they could see" ([page](https://www.nasa.gov/image-article/solar-eclipse-of-the-heart/) [page]) | Keep |
| 10 | L6 | "their photos" (the crew took them) | OK | "Captured by the Artemis II crew during their lunar flyby" (same release [page]). Caution: some other eclipse images came from a camera on Orion's solar array wing (e.g. art002e016318 [search]), so use **art002e009301** | Keep |
| 11 | L6 | The photos "showed stars", not only planets | OK | NASA caption: "Also visible are stars, typically too faint to see when imaging the Moon"; "but with the Moon in darkness stars are readily imaged" (same release [page]). Other frames name only planets: Venus in art002e009298, Saturn and Mars in art002e009571 [page] | Keep |
| 12 | L7 | Stars "never missing"; the camera was "looking at something brighter" | OK (simplified) | Follows from #4 to #6 and #11 | Keep |
| 13 | Visuals L1, L2, L7, L8 | Apollo 11 photo of Aldrin, AS11-40-5903 | CHECK | Public domain (US), author Neil Armstrong ([Commons](https://commons.wikimedia.org/wiki/File:Aldrin_Apollo_11_original.jpg) [page]). **The widely shared version was edited: black sky was added above Aldrin's head** (same page). In a video answering "is it fake?", viewers could use that against us | Use the unedited file below, not the edited one. It has little sky above him, so the headline and star may need a plain black panel or a different Apollo photo. Owner to confirm the look |
| 14 | Visual L6 | Artemis II eclipse photo is public domain | OK | Commons tag: "in the public domain in the United States because it was solely created by NASA" ([file](https://commons.wikimedia.org/wiki/File:Solar_eclipse_taken_from_Artemis_II_-_April_2026.jpg) [page]). NASA's image page credits only NASA | Use the file below; the cartoon fallback should not be needed |

## Image files
| Use | Commons file | Licence | Size | Direct URL |
|-----|--------------|---------|------|------------|
| Apollo 11 | `Aldrin_Apollo_11_original.jpg` | Public domain (US) | 3912 x 3936 | https://upload.wikimedia.org/wikipedia/commons/9/98/Aldrin_Apollo_11_original.jpg |
| Artemis II eclipse | `Solar_eclipse_taken_from_Artemis_II_-_April_2026.jpg` | Public domain (US) | 8256 x 5504 | https://upload.wikimedia.org/wikipedia/commons/3/3f/Solar_eclipse_taken_from_Artemis_II_-_April_2026.jpg |
| **Do not use** | `Art002e009301_(55515611141).jpg` | **CC BY-SA 4.0** (reprocessed by Simeon Schmauß) | 8256 x 5504 | Same shot, but "Image: NASA" alone would be the wrong credit |

## Notes for the visual step
- I did not view either image. Check that the eclipse photo's real stars survive the vertical crop, scaling and darkening.
- The orange star in line 6 is added to a real photo, so it must look clearly like a cartoon.
- Exposure of the eclipse shot: Nikon Z 9, f/2, 2 seconds, ISO 1600 (metadata on the CC BY-SA file page [page]). That is about 500 times longer than 1/250 s and supports the script. It is not in the script.
- NASA's [media rules](https://www.nasa.gov/nasa-brand-center/images-and-media/) [page] say its images must not imply endorsement, and that identifiable people may need permission in commercial use. The line 8 end card puts LIKE / COMMENT / SUBSCRIBE over the Aldrin photo; a plain or Moon-only background would avoid the question.

## CHECK list for the owner
1. **#1 "Space photos ... no stars"**: keep, or swap "space" for "Moon".
2. **#8 Street light line**: keep, or use "near street lights, stars can vanish".
3. **#13 Aldrin photo**: use the unedited original and confirm the look with less sky.
