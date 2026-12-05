# Fact-check: Episode 4, How GPS Really Finds You

Summary: 11 claims checked, 0 fixed (no clear errors), 3 for the owner (CHECK), 8 OK or OK (simplified). Script not edited (about 117 spoken words, Visual notes intact), so `prep_script.py` was not re-run. This session had no shell, and gps.gov was not reachable (host not on the network allow-list), so sources are NOAA, Penn State, EBSCO and others. Allow www.gps.gov and re-check if you want a primary GPS.gov citation.

| # | Paragraph | Claim | Verdict | Source | Suggested wording |
|---|-----------|-------|---------|--------|-------------------|
| 1 | Hook | GPS works without your phone sending a signal to a satellite | OK | [NOAA geodesy tutorial](https://oceanservice.noaa.gov/education/tutorial_geodesy/geo09_gps.html), [Penn State](https://courses.ems.psu.edu/natureofgeoinfo/web/node/1796) | None |
| 2 | Hook | "Most people think your phone sends a signal to a satellite" | CHECK | Opinion claim, no survey found | Owner's verbatim hook. Safer: "Many people assume your phone sends a signal to a satellite" |
| 3 | Satellites only broadcast | Your phone sends nothing to the satellites (receiver is passive) | OK (simplified) | [Penn State](https://courses.ems.psu.edu/natureofgeoinfo/web/node/1796), [HowStuffWorks](https://electronics.howstuffworks.com/gps.htm). Phones do use mobile data for A-GPS, but that goes to the network, not the satellites. | None. Optional: "Your phone sends nothing to the satellites" is accurate as worded. |
| 4 | Satellites only broadcast | Satellites broadcast the time they sent each signal | OK | [Penn State](https://courses.ems.psu.edu/natureofgeoinfo/web/node/1796), [Wikipedia: Pseudorange](https://en.wikipedia.org/wiki/Pseudorange). The signal carries a time stamp (plus orbit data). | None |
| 5 | Delay equals distance | Later arrival means a farther satellite | OK | [Penn State](https://courses.ems.psu.edu/natureofgeoinfo/web/node/1796) | None |
| 6 | Delay equals distance | Delay times speed of light gives distance | OK (simplified) | [Wikipedia: Pseudorange](https://en.wikipedia.org/wiki/Pseudorange). It is strictly a pseudorange until the clock error is removed, which the next paragraph covers. | None |
| 7 | Delay equals distance | Three distances cross at one spot | OK (simplified) | [NOAA](https://oceanservice.noaa.gov/education/tutorial_geodesy/geo09_gps.html). In 3D three spheres meet at two points and one is discarded as off Earth or in space. | Optional: "Three distances narrow it to one spot" |
| 8 | The twist | Phone clock is cheap, much less accurate than satellite atomic clocks | OK (simplified) | [EBSCO](https://www.ebsco.com/research-starters/engineering/global-positioning-system-gps), [NOAA](https://oceanservice.noaa.gov/education/tutorial_geodesy/geo09_gps.html) | None |
| 9 | The twist | One millionth of a second of error is three hundred metres | CHECK (arithmetic OK, compressed) | Speed of light is 299,792,458 m/s, so about 299.8 m per microsecond, which rounds to 300 m. The wording is slightly ambiguous: it is a clock error of one microsecond that gives roughly 300 m of range error. | "a clock error of just one millionth of a second throws your distance off by about three hundred metres" (adds "about", names it a range error; check word count if used) |
| 10 | The twist | A fourth satellite fixes the clock | CHECK (compressed) | [NOAA](https://oceanservice.noaa.gov/education/tutorial_geodesy/geo09_gps.html), [Scientific American](https://www.scientificamerican.com/article/how-do-gps-devices-work/). Strictly, the fourth measurement lets the phone solve for its own clock error, which is a fourth unknown alongside x, y and z. It does not make the phone's clock accurate. | "A fourth satellite lets your phone work out its clock error" (about the same length) |
| 11 | Payoff | Needs at least four satellites | OK | [NOAA](https://oceanservice.noaa.gov/education/tutorial_geodesy/geo09_gps.html), [Wikipedia: Pseudorange](https://en.wikipedia.org/wiki/Pseudorange). Fewer can give a 2D fix if altitude is known, but four is the standard for a full 3D fix plus clock. | None |

## Owner decisions
- #2: the hook is your verbatim wording. Keep it, or soften to "Many people".
- #9: keep the short form, or add "about" and say it is a distance error.
- #10: "fixes the clock" is a common shortcut. "Works out its clock error" is more exact.

Note: the "1 millionth of a second = 300 m" on-screen label in the Visual notes matches #9, so change it too if the owner changes the line.
