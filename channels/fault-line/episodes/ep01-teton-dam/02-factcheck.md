# Fact-check: EP01 Teton Dam narration script (`02-script.md`)

Checked on 2026-12-08. This follows `.claude/skills/fact-checking` and the Fault Line rule to use official findings only. It covers every narration paragraph and every Visual note. Rows already verified in `01-factcheck.md` are reused; their row numbers are given as "01-#".

## Summary
- **60 claims checked:** 48 OK (VERIFIED, some simplified), 9 FIX (CORRECTED in the script), 3 CHECK (CONFLICT/UNVERIFIED, for the owner).
- **Fixes applied to the script:** rows 1, 4, 18, 19, 31, 37, 41, 43 and 46, made as 11 line-level edits (listed at the bottom). Numbers are kept as words and the paragraph/Visual format is unchanged.
- **Owner decides:** row 59 (the title's framing), row 47 (death toll: keep both figures as now?), row 60 (the "Teton Dam Sequence" photo is not found on Commons).
- `pipeline/prep_script.py` was **not re-run**: this agent had no shell tool. Run `python3 pipeline/prep_script.py channels/fault-line/episodes/ep01-teton-dam` (or the channel's equivalent) before voicing.
- **Network:** `www.usbr.gov` **resolved this time.** The Reclamation Teton page and the "Flood Travel Time" PDF were opened. `pubs.usgs.gov` and `damfailures.org` were not retried, because nothing in this script depends on them.

## Sources opened
- **[PANEL]** Independent Panel, *Report to U.S. Dept. of the Interior and State of Idaho on Failure of Teton Dam*, Dec 1976. Full text: https://archive.org/stream/reporttousdepart00inde/reporttousdepart00inde_djvu.txt
- **[IRG77]** Interior Teton Dam Failure Review Group, *Failure of Teton Dam: A Report of Findings*, Apr 1977. Full text: https://archive.org/stream/failureoftetonda00teto/failureoftetonda00teto_djvu.txt
- **[USBR-FT]** Reclamation, "Teton Dam - Flood travel time" (graphic PDF): https://www.usbr.gov/pn/snakeriver/dams/uppersnake/teton/4_Flood%20Travel%20Time_508.pdf
- **[USBR]** Reclamation, Teton Dam page: https://www.usbr.gov/pn/snakeriver/dams/uppersnake/teton/
- **[CW]** Wikimedia Commons, File:Teton_Dam_Embankment_Leak_-_DPLA_-_fee62ebfb4a83f7a00334af1e3dbc6bc.jpg, and Category:Teton Dam Flood

Page numbers are taken from the archive.org OCR text. Spot-check them in the PDF before putting any of them on screen.

## Table

| # | Paragraph | Claim | Verdict (status) | Source | Suggested wording / note |
|---|---|---|---|---|---|
| 1 | Cold open, line 10 | "Shortly after seven ... muddy water is reported on the right side" | **FIX (CORRECTED)** | IRG77 Table 1 p. 47, item 3: 7:00 a.m. "Slightly turbid leakage first noted near El. 5200". PANEL p. 2-1: first indication "at about 7:00 a.m." | Now reads: "At about seven in the morning, cloudy water is reported..." |
| 2 | Cold open | 9:00 p.m. on 4 June: no visible leak at the dam | OK (VERIFIED) | IRG77 p. 42 ("9:00 p.m. the previous night"); IRG77 ch. 3: "No additional seepage locations were found as of 9:00 p.m. on June 4" | "an inspection" is a fair reading |
| 3 | Cold open | About five hours later the dam was breached | OK (VERIFIED) | IRG77 p. 41 / Table 1 (about 5 h). 01-24 | - |
| 4 | Cold open, line 14 | Investigators "concluded the failure had begun years before anyone saw a drop" | **FIX (CORRECTED)** | Neither report says the failure *began* years earlier. PANEL Concl. 13-14 and IRG77 Abstract trace the *causes* to geology and design decisions. The piping itself developed during the first filling | Now reads: "traced its causes to decisions made years before anyone saw a drop" |
| 5 | Cold open, Visual line 8 | Image "Teton Dam Embankment Leak", 5 June 1976, USBR / National Archives, public domain | OK (VERIFIED) | CW file page: dated 5 June 1976; National Archives at Denver (NAID 28894684); creator Bureau of Reclamation; "No Copyright - United States" | Commons notes the image may not be PD outside the US. Log this in sources.md |
| 6 | Ch. 1 | Teton River, eastern Idaho, "upper Snake River country" | OK (VERIFIED, simplified) | USBR-FT map (Teton River into Henry's Fork and the Snake); Reclamation files Teton under "Upper Snake" (USBR URL path) | - |
| 7 | Ch. 1 | The river cuts through a deep canyon | OK (VERIFIED) | IRG77 Abstract p. v: "steep-walled canyon" | - |
| 8 | Ch. 1 | Authorized 1964 (Sept), Bureau of Reclamation | OK (VERIFIED) | 01-21c (PANEL p. v; IRG77 p. 20) | - |
| 9 | Ch. 1 | Contract Dec 1971; work began Feb 1972 | OK (VERIFIED) | 01-21c | - |
| 10 | Ch. 1 | "For almost four years" of construction | OK (VERIFIED) | Feb 1972 to 26 Nov 1975 is about 3 years 9 months. 01-21c, 01-4 | - |
| 11 | Ch. 1 | Topped out Nov 1975; 305 ft above riverbed | OK (VERIFIED) | 01-4, 01-21a; IRG77 Abstract ("305-foot-high") | - |
| 12 | Ch. 1 | Crest about 3,100 ft; about 10 million cu yd | OK (VERIFIED) | 01-21b | - |
| 13 | Ch. 1 | 288,000 acre-feet, about "almost three hundred thousand acres a foot deep" | OK (VERIFIED) | 01-21d (one acre-foot is one acre at one foot deep) | - |
| 14 | Ch. 1 | Dam meant to store snowmelt and release it when needed | OK (simplified) | General project purpose. Not a contested claim | - |
| 15 | Ch. 2 | Earth dam: fill for weight and shape, plus a core of fine, low-permeability soil | OK (simplified) | IRG77 Abstract: "zoned earthfill embankment with a thick central silt core" | - |
| 16 | Ch. 2 | Core of windblown silt, which investigators called erodible | OK (VERIFIED) | PANEL Concl. 4 p. vii: windblown clayey silts "highly erodible" | - |
| 17 | Ch. 2 | Canyon walls of "jointed rock, split by cracks" | OK (VERIFIED) | IRG77 Abstract: rhyolite welded ash-flow tuff with "prominent and abundant open joints and fissures". PANEL Concl. 3: "moderately to intensely jointed"; PANEL p. 1-1 | - |
| 18 | Ch. 2, line 40 | Key trenches filled with core soil, "locking the dam into the walls" | **FIX (CORRECTED)** - engineering | A key trench is a seepage cutoff: it carries the impervious core down through the upper, most jointed rock. It is not an anchor. IRG77 Abstract: "Deep key trenches were provided in both abutments" | Now reads: "...filled them with core soil, so water could not simply flow around the core through the upper rock." |
| 19 | Ch. 2, line 43 | Grout curtain "meant to seal one [rock] from the other [core]" | **FIX (CORRECTED)** - engineering | A grout curtain is a seepage barrier *within* the foundation rock. Separately, the reports fault the sealing of the rock *surface* under the core (IRG77 Abstract: "rock surface was not adequately sealed under the impervious core"; PANEL Concl. 7: rock under the grout cap not adequately sealed) | Now reads: "...and the curtain meant to seal the rock." The earlier sentence ("pumped cement grout into the rock to seal the cracks") is OK |
| 20 | Ch. 2 | Grout curtain beneath the trenches | OK (VERIFIED) | IRG77 Abstract: "A deep grout curtain was constructed under the entire length of the dam" | - |
| 21 | Ch. 3 | Filling began 3 Oct 1975, nearly two months before topping out, and never stopped | OK (VERIFIED) | 01-4 (3 Oct to 26 Nov is 54 days) | - |
| 22 | Ch. 3 | 1971 criteria: unrestricted to El. 5200, then 1 ft/day | OK (VERIFIED) | 01-5 (PANEL ch. 10) | - |
| 23 | Ch. 3 | 23 Mar 1976: about 2 ft/day approved by the head of design and construction; El. 5200 passed 22 Apr | OK (VERIFIED) | 01-5 | - |
| 24 | Ch. 3 | Average 3 ft/day 11 May-5 June; 4.3 ft on 18 May | OK (VERIFIED) | 01-5 | - |
| 25 | Ch. 3 | Main outlet (3,400 cfs) unfinished, lining being painted; auxiliary outlet 850 cfs could not keep up | OK (VERIFIED) | 01-11 | - |
| 26 | Ch. 3 + Visual | Quote "virtual non-control of the reservoir filling rate" | OK (VERIFIED, verbatim) | PANEL p. 10-15: "This resulted in virtual non-control of the reservoir filling rate during the late spring of 1976." | Attribution "Independent Panel, December 1976" is correct |
| 27 | Ch. 4 | No seepage recorded before 3 June | OK (VERIFIED) | PANEL p. 2-2: "No other records have been found by the Panel of leaks or seepage on June 3 or earlier" | The phrase "Through eight months of filling" is OK (3 Oct to 3 June) |
| 28 | Ch. 4 | 3 June: clear water in the right wall well over 1,000 ft downstream; two springs of about 40 and 60 gpm | OK (VERIFIED) | IRG77 ch. 3: seeps 1,300 and 1,500 ft downstream, "60 and 40 gpm" | - |
| 29 | Ch. 4 | 4 June: clear seep roughly 160-200 ft below the toe, about 20 gpm | OK (VERIFIED, "roughly") | IRG77 ch. 3 text: "150 to 200 feet" and about 20 gpm (figure legend 10-20 gpm). Table 1 / 01-7b: 160-200 | "Roughly" covers both. Optional: "a hundred and fifty to two hundred" |
| 30 | Ch. 4 | Clear seepage near a new reservoir "is not unusual" | OK (simplified) | Staff view in PANEL pp. 2-1, 2-2, 2-6 ("appeared rather natural"; "no concern because the water was clear"). General engineering principle | - |
| 31 | Ch. 5, line 80 | "Shortly after seven" + "The two investigations disagree about the exact time of that first report" | **FIX (CORRECTED)** | The Panel does **not** disagree. PANEL p. 2-1: first indication "at about 7:00 a.m."; p. 2-8: "the seeps at El. 5045 and El. 5200 were both active as early as 7:00 a.m." Aberle's 9:00 a.m. visit to the El. 5200 leak is one witness's account, not the Panel's finding. IRG77 Table 1: 7:00 a.m. | Now reads: "At about seven, slightly cloudy water was reported... Both investigations put the first sign of trouble at about that hour." The Visual note "time differs between reports" was removed and the HTML source comment updated |
| 32 | Ch. 5 | 7:30-8:00 muddy at the right toe; 8:30 20-30 cfs; 9:20 40-50 cfs | OK (VERIFIED) | IRG77 Table 1 p. 47, items 4, 5, 7 | - |
| 33 | Ch. 5 | Piping explained: muddy water means soil is being carried; the eroded channel grows | OK (simplified, correct) | PANEL Concl. 13 ("failure resulted from piping"). Standard definition | - |
| 34 | Ch. 5 Visual | Flow path through the right key trench and out at the toe | OK (simplified) | PANEL letter p. iv: piping deep in the right foundation key trench | - |
| 35 | Ch. 5 | "Staff took the first steps to open the unfinished main outlet" | OK (VERIFIED) | PANEL p. 2-21: "they took initial steps to open the river outlet". No time is given, and the script gives none | - |
| 36 | Ch. 5 | Reservoir just over 3 ft below spillway (Visual: 3.3 ft below sill) | OK (VERIFIED) | 01-2 (PANEL p. v) | - |
| 37 | Ch. 5, line 95 | Panel: speed of filling "did not materially cause the failure" | **FIX (CORRECTED)** - paraphrase too strong | PANEL Concl. 6 p. vii: "the conditions which caused the piping and consequent failure of the dam were not materially affected by the fact that the reservoir was filled at a more rapid rate" | Now reads: "...concluded that the faster filling did not materially affect the conditions that caused the failure." |
| 38 | Ch. 5 + Visual | Quote "a similar failure would have occurred at some later date" (Panel, Conclusion 6, Dec 1976) | OK (VERIFIED, verbatim) | PANEL Concl. 6 p. vii | - |
| 39 | Ch. 5 + Visual | Quote "not believed to have affected Teton Dam" (Interior Review Group, Apr 1977) | OK (VERIFIED, verbatim) | IRG77 p. 86 (1 ft/day vs 4.3 ft/day) | - |
| 40 | Ch. 5 | Leak was watched and measured; muddy flow existed for only a few hours | OK (VERIFIED) | IRG77 Table 1 (flow estimates 8:30, 9:20 ...); PANEL ch. 2 | - |
| 41 | Ch. 5 Visual, line 99 | Amber highlight moves to "Dec 1971 contract" as the root of the failure | **FIX (CORRECTED)** - implied blame | Both reports say the dam was built as designed (IRG77 Abstract; PANEL Concl. 5) and put the cause in geology and *design* (PANEL Concl. 14). Highlighting the construction contract implies construction was at fault | Now reads: "the amber highlight moves back to the design years before construction" |
| 42 | Ch. 6 | 10:43 a.m.: sheriff called, evacuation notice; more than an hour before the breach | OK (VERIFIED) | IRG77 Table 1 item 11; PANEL pp. 2-20/2-21: "at about 10:43 a.m. notified the Sheriffs Offices of Madison and Fremont Counties" (74 min before 11:57) | Optional: "county sheriffs" (the Panel names two counties) |
| 43 | Ch. 6, line 103 | Panel "described the downstream warnings as timely" | **FIX (CORRECTED)** - hedge dropped | PANEL p. v: "Although downstream warnings are believed to have been timely" | Now reads: "...later wrote that the downstream warnings were believed to have been timely." |
| 44 | Ch. 6 | 11:55 crest collapses; 11:57 breached; reservoir nearly full | OK (VERIFIED) | IRG77 Table 1 items 18, 19; 01-9, 01-2 | - |
| 45 | Ch. 6 | Reservoir essentially empty by 5-6 p.m. | OK (VERIFIED) | IRG77 Table 1 item 20; USBR-FT: "5 p.m. Majority of the Teton Reservoir is emptied" | - |
| 46 | Ch. 6 Visual, line 110 | Towns on flood map: Wilford, Sugar City, Rexburg | **FIX (CORRECTED - Visual note filled in; towns now VERIFIED)** | USBR-FT: floodwaters reached Wilford 12:15 p.m., Sugar City 1 p.m., Rexburg 2:30 p.m. (10-15 ft wave). IRG77: "Major damage occurred in the towns of Rexburg and Sugar City." CW: archival photo sets "Teton Dam Flood - Wilford / Sugar City / Rexburg" | Visual now names the three towns. Arrival times stay off screen as written, though USBR-FT now supports them if wanted |
| 47 | Ch. 6 | Deaths: review group 11, panel 14 | **CHECK (CONFLICT, attribution VERIFIED)** | IRG77 p. 42: "the loss of eleven lives". PANEL p. v: "deaths of 14 persons". USBR page today: "loss of 11 lives" | The attribution in the script is correct. Owner: keep "eleven to fourteen" with both attributions (as now), or lead with eleven as Reclamation's current figure. Do not explain the gap on air |
| 48 | Ch. 6 | About 25,000 homeless; 16,000-20,000 livestock lost | OK (VERIFIED) | IRG77 p. 42 | - |
| 49 | Ch. 6 | Damage estimates $400 million to $1 billion at the time | OK (VERIFIED) | PANEL p. v ("estimated variously from 400 million to one billion dollars") | - |
| 50 | Ch. 6 | "Within a year, more than $138 million in claims had already been paid" | OK (VERIFIED) | IRG77 p. 48: "As of March 16, 1977 ... The Bureau has paid over $138 million on 4,938 claims." That is about 9 months after the failure, so "within a year" holds | - |
| 51 | Ch. 7 | "Within weeks" a panel of nine engineers and geologists, chaired by Wallace Chadwick, was appointed | OK (VERIFIED) | 01-12: appointment letters dated 11, 23 and 30 June 1976; nine members (PANEL p. iii, p. 1-9) | - |
| 52 | Ch. 7 | Report delivered at the end of 1976; piping of the core deep in the right key trench | OK (VERIFIED) | 01-12 (transmitted 31 Dec 1976); 01-13 (PANEL letter p. iv) | - |
| 53 | Ch. 7 | Erodible windblown silt against jointed rock; rock not adequately sealed; "too much was expected of the grout curtain" | OK (VERIFIED, verbatim) | PANEL Concl. 4, 7 pp. vii-viii | - |
| 54 | Ch. 7 + Visual | Quote "a combination of geological factors and design decisions" | OK (VERIFIED, verbatim) | PANEL Concl. 14 p. ix | - |
| 55 | Ch. 7 | IRG (Apr 1977): core not protected against internal erosion; defensive measures available at the time should have been used; core cracking most probable | OK (VERIFIED) | IRG77 Abstract p. v: "Defensive measures were within the state-of-the-art ... and should have been used"; "most probable physical mode of failure was cracking of the impervious core material" | - |
| 56 | Ch. 7 Visual | Quote "inadequate protection of the impervious core material from internal erosion" | OK (VERIFIED, verbatim) | IRG77 Abstract p. v | - |
| 57 | Ch. 7 | Panel admitted the exact trigger may never be known | OK (VERIFIED) | PANEL Concl. 13 | - |
| 58 | Ch. 7 | Both found the dam built as designed; both found water eroded the core; both point to earlier decisions | OK (VERIFIED, simplified) | IRG77 Abstract ("in agreement with the plans and specifications"); PANEL Concl. 5 (conformed to design "in all significant aspects except scheduling"); 01-26 | The Panel's "except scheduling" is left out. That is acceptable because Concl. 6 is covered in chapter 5 |
| 59 | Title (line 1) | "They Knew the Teton Dam Was Leaking. Then What?" | **CHECK** | The record: clear seeps known 3-4 June, judged normal by staff (PANEL ch. 2); muddy leakage from about 7:00 a.m. on 5 June, and the response began the same morning. Both reports say faster filling and the morning response did not decide the outcome | Not false, but it can read as "they knew for a long time and did nothing", which goes beyond the findings. Owner decides. A safer alternative: "The Teton Dam Leaked for Five Hours. The Cause Was Years Older." |
| 60 | Ch. 6 Visual, line 107 | Photo set "Teton Dam Sequence" on Wikimedia Commons, USBR origin | **CHECK (UNVERIFIED)** | A Commons search for "Teton Dam Sequence" returned no results. Category:Teton Dam shows only 2 files; Category:Teton Dam Flood has 219 (mostly downstream damage) | Visual artist: find the breach-sequence frames (try the DPLA / National Archives "Teton Dam" items) and log the licence per file before use |

Also checked and fine: the closing lines ("Not because someone missed a leak that week ... the cracked rock and the design laid over it") match PANEL Concl. 14 and IRG77. The hook question and the "most people think" framing are opinion and need no source. The Visual number callouts (lines 25, 28, 51, 54, 57, 60, 71, 74, 84, 90, 113, 117, 122) repeat the verified figures above.

## Script edits made (all in `02-script.md`)
1. Line 10: "Shortly after seven in the morning, muddy water" became "At about seven in the morning, cloudy water" (row 1).
2. Line 12 (HTML comment): the source note was updated to the Panel's p. 2-1 / 2-8 finding of about 7:00 a.m. (row 31).
3. Line 14: "concluded the failure had begun years before" became "traced its causes to decisions made years before" (row 4).
4. Line 40: "locking the dam into the walls" became "so water could not simply flow around the core through the upper rock" (row 18).
5. Line 43: "the curtain meant to seal one from the other" became "the curtain meant to seal the rock" (row 19).
6. Line 80: "Shortly after seven" became "At about seven". "The two investigations disagree ..." became "Both investigations put the first sign of trouble at about that hour." (row 31)
7. Line 81 (Visual): the muddy note "time differs between reports" was removed (row 31).
8. Line 95: "the speed of filling did not materially cause the failure" became "the faster filling did not materially affect the conditions that caused the failure" (row 37).
9. Line 99 (Visual): the highlight on "Dec 1971 contract" became "the design years before construction" (row 41).
10. Line 103: "described the downstream warnings as timely" became "wrote that the downstream warnings were believed to have been timely" (row 43).
11. Line 110 (Visual): the town labels were confirmed: Wilford, Sugar City, Rexburg (row 46).

(That is 11 line-level edits covering 9 FIX rows: row 31 needed three edits, and row 46 is a Visual completion.)
