# Episode 5 - photo credits

Status 2026-12-05: licences were checked on the live Wikimedia Commons file pages
(API + page wikitext). **Files are NOT downloaded yet.** The network proxy refused
`upload.wikimedia.org` and `images-assets.nasa.gov` (HTTP 403 on CONNECT). Once a
host is allowed, download each "Original file" URL with curl, check it with `file` and PIL,
and downscale to a 2400 px max long side if it is over about 3 MB.

All three are US Government (NASA) works in the **public domain**, so no attribution
is legally required. The credit lines below are a courtesy and good practice.

| Planned filename | Title | Author / creator | Source page | Licence (as stated on source page) | On-screen / description credit |
|---|---|---|---|---|---|
| `jet-in-flight_nasa-b757.jpg` | NASA B-757 aircraft - EL-1999-00109 ("NASA's B-757 in flight over Langley Research Center", 1996-06-18) | NASA/Langley Research Center | https://commons.wikimedia.org/wiki/File:NASA_B-757_aircraft_-_EL-1999-00109.jpg | Public domain - `{{PD-USGov-NASA}}` (work of NASA, not copyrighted in the US) | Photo: NASA |
| `wake-vortex_nasa-langley.jpg` | Airplane vortex edit ("Wake Vortex Study at Wallops Island", 1990-05-04) | NASA Langley Research Center (NASA-LaRC); edited by Fir0002 | https://commons.wikimedia.org/wiki/File:Airplane_vortex_edit.jpg | Public domain - `{{PD-USGov-NASA}}`; NASA Photo ID EL-1996-00130 (alt. L90-5919). Commons metadata: "Public domain", AttributionRequired = false | Photo: NASA Langley |
| `wind-tunnel-smoke_f16xl-model.jpg` (optional) | Flow Visualization 4 % Scale F-16XL Scamp (1992-10-06) | NASA Langley Research Center (Commons "author" field says Glenn Research Center; the NASA ID is a Langley ID) | https://commons.wikimedia.org/wiki/File:Flow_Visualization_4_%25_Scale_F-16XL_Scamp_DVIDS704669.jpg | Public domain - `{{PD-USGov-Military}}` tag on the page; NASA Photo ID EL-1996-00201 (alt. L92-11006), via DVIDS 704669 / NASA on The Commons | Photo: NASA |

Original files (2026-12-05):
- B-757: https://upload.wikimedia.org/wikipedia/commons/1/1c/NASA_B-757_aircraft_-_EL-1999-00109.jpg (3040x2590, 1.0 MB)
- Vortex: https://upload.wikimedia.org/wikipedia/commons/f/fe/Airplane_vortex_edit.jpg (2976x2420, 1.0 MB)
- F-16XL: https://upload.wikimedia.org/wikipedia/commons/5/5e/Flow_Visualization_4_%25_Scale_F-16XL_Scamp_DVIDS704669.jpg (2400x3000, 5.2 MB, needs downscaling to stay under 3 MB)

Note on the vortex photo: a third-party site lists it as CC BY-NC-SA. That is wrong.
The Commons source page states Public domain (PD-USGov-NASA).

## Download status (2026-12-05, manager)
Downloaded from Wikimedia Commons standard thumbnails (upload.wikimedia.org was reachable; earlier 403 was transient, 2400px thumbs return 400, 1920px works):
- `b757.jpg` 1920x1636 - NOTE: bottom ~110 px is a NASA caption bar ("NASA B-757 aircraft ... EL-1999-00109"); crop it out (use y < 1520) in scenes.
- `vortex.jpg` 1920x1561 - red smoke wake vortex behind a crop-duster (NASA Langley). Looks great.
- `f16xl_smoke.jpg` 1920x2400 portrait - F-16XL model in smoke/laser tunnel, red/blue lighting (optional).
Checked visually by the manager; all are real JPEGs (file + PIL).

# Episode 6 - satellite / Earth imagery (added 2026-12-06, visual-artist)

All five are NASA works, **public domain** (`{{PD-USGov-NASA}}` confirmed on each Commons file page via the
API page wikitext, 2026-12-06; Commons LicenseShortName "Public domain"). Downloaded as standard 1920 px
thumbnails from upload.wikimedia.org (the API now returns thumb.wikimedia.org URLs, which the proxy blocks -
rewrite the host to upload.wikimedia.org). Checked with `file` + PIL and viewed. On-screen credit: "Photo: NASA".

| File | Size | Title / source page | Author | Licence | Notes |
|---|---|---|---|---|---|
| `blue_marble_apollo17.jpg` | 1920x1921 | "The Earth seen from Apollo 17" (AS17-148-22727, "The Blue Marble", 1972-12-07) https://commons.wikimedia.org/wiki/File:The_Earth_seen_from_Apollo_17.jpg | NASA / Apollo 17 crew | PD-USGov-NASA | Full Earth, Africa/Arabia, Antarctica at the bottom; north is up |
| `snow_central_europe_modis.jpg` | 1920x1509 | "Snow in central Europe (MODIS 2017-01-28)" https://commons.wikimedia.org/wiki/File:Snow_in_central_Europe_(MODIS_2017-01-28).jpg | Jeff Schmaltz, MODIS Land Rapid Response Team, NASA GSFC | PD-USGov-NASA | Snowy Alps / France / N. Italy in January - "northern winter" |
| `britain_snow_modis.jpg` | 1920x2806 (portrait) | "Britain under snow by MODIS on Terra satellite" (2013-01) https://commons.wikimedia.org/wiki/File:Britain_under_snow_by_MODIS_on_Terra_satellite.jpg | NASA / Terra MODIS | PD-USGov-NASA | Portrait - good full-bleed for 9:16 (not used in Ep 6) |
| `australia_blue_marble.jpg` | 1920x1580 | "Australia satellite plane" (Blue Marble composite) https://commons.wikimedia.org/wiki/File:Australia_satellite_plane.jpg | Reto Stöckl / NASA Goddard Space Flight Center | PD-USGov-NASA | Whole continent, cloud-free (not used in Ep 6) |
| `western_australia_jan_modis.jpg` | 1920x1639 | "Western Australia (MODIS 2017-01-27)" https://commons.wikimedia.org/wiki/File:Western_Australia_(MODIS_2017-01-27).jpg | Jeff Schmaltz, MODIS Land Rapid Response Team, NASA GSFC | PD-USGov-NASA | Red-earth coast in January - "Australian summer" |

Derived drawing: `channel/library/drawings/earth_disc.png` (1200x1200 RGBA) - the Earth disc cut out of
`blue_marble_apollo17.jpg` with a transparent background (for orbits/tilt diagrams; `image` + `rotate` works).
Credit "Photo: NASA".

## Added for Episode 7 (2026-12-07, visual-artist)
| File | Size | Title / source page | Author | Licence | Notes |
|---|---|---|---|---|---|
| `astronaut_mccandless_eva_1984.jpg` | 1920x1920 | "Bruce McCandless II during EVA in 1984" (STS-41-B, NASA photo S84-27017, first untethered spacewalk with the MMU, 1984-02-07) https://commons.wikimedia.org/wiki/File:Bruce_McCandless_II_during_EVA_in_1984.jpg | NASA | Public domain - PD-USGov-NASA (NASA work; owner approved this free PD photo for Ep 7). Note: the Commons API returned no JSON on 2026-12-07, so the tag was not re-read live; it is the well-known NASA PD image | Floating astronaut over Earth, black space top half. Downloaded as the 1920 px standard thumb https://upload.wikimedia.org/wikipedia/commons/thumb/9/91/Bruce_McCandless_II_during_EVA_in_1984.jpg/1920px-Bruce_McCandless_II_during_EVA_in_1984.jpg (the original URL gave 429). Credit "Photo: NASA" |

## Added for Episode 8 (2026-12-08, visual-artist)
| File | Size | Title / source page | Author | Licence | Notes |
|---|---|---|---|---|---|
| `black_marble_americas_night.jpg` | 1920x1920 | "Black Marble Americas" (Earth at night, Suomi NPP VIIRS, 2012) https://commons.wikimedia.org/wiki/File:Black_Marble_Americas.jpg | NASA Earth Observatory / NOAA NGDC (Suomi NPP VIIRS) | Public domain - PD-USGov-NASA (NASA work). Note: the Commons API was rate-limited (429) on 2026-12-08, so the tag was NOT re-read live; it is the well-known NASA Black Marble 2012 release | Night-side globe with North/South America city lights, black space around it. Downloaded as the 1920 px standard thumb https://upload.wikimedia.org/wikipedia/commons/thumb/1/1a/Black_Marble_Americas.jpg/1920px-Black_Marble_Americas.jpg (first try 429, retry after 60 s worked). Used with tint {"color": "#2B4FB0", "amount": 0.32} to lift the blacks to a readable blue. Credit "Image: NASA" |

Drawings added for Ep 8 (made with our own renderer, no outside source; `channel/library/drawings/`, transparent PNG):
`tree.png` (leafy round evergreen, `tree` type with `crown: "round"`), `tree-fir.png` (fir, `tree` type default),
`thermometer-post.png` (weather-station thermometer on a post, `thermometer` type with `post`),
`car-frosty.png` (red car with frost ferns on the glass, `car` + `frost` types).

## Added for Episode 9 (2026-12-09, visual-artist)
Flat (equirectangular, 2:1) world maps - used to render our own orthographic globes with a REAL day/night line
(`episodes/ep09-*/globe.py`: `render_globe(day, night, out, utc_time, lat0, lon0, cx, cy, R)`; NOAA sun formulas).
Licence: both pages showed Commons LicenseShortName "Public domain" in the API extmetadata on 2026-12-09 (NASA works,
PD-USGov-NASA). Credit "Image: NASA".

| File | Size | Title / source page | Author | Licence | Notes |
|---|---|---|---|---|---|
| `nasa_blue_marble_world_day.jpg` | 1920x960 | "Whole world - land and oceans 12000" (Blue Marble, cloud-free) https://commons.wikimedia.org/wiki/File:Whole_world_-_land_and_oceans_12000.jpg | NASA/Goddard Space Flight Center | Public domain (API LicenseShortName, 2026-12-09) | Standard 1920 px thumb https://upload.wikimedia.org/wikipedia/commons/thumb/8/8f/Whole_world_-_land_and_oceans_12000.jpg/1920px-Whole_world_-_land_and_oceans_12000.jpg (the 3840 px thumb and the 24000 px original kept returning 429 for ~15 min; 1920 worked on the 4th try). A sharper 3840 px version would help close-up globes - retry later |
| `nasa_black_marble_world_night.jpg` | 3840x1920 | "The earth at night" (Black Marble 2012, Suomi NPP VIIRS) https://commons.wikimedia.org/wiki/File:The_earth_at_night.jpg | NASA Earth Observatory | Public domain (API LicenseShortName, 2026-12-09) | Standard 3840 px thumb https://upload.wikimedia.org/wikipedia/commons/thumb/b/ba/The_earth_at_night.jpg/3840px-The_earth_at_night.jpg. City lights on the night side of the rendered globes |

Drawings added for Ep 9 (own renderer, no outside source; `channel/library/drawings/`, transparent PNG):
`office-door.png` (office front with open lit door), `home-door.png` (brick house front, blue door),
`sunset-window.png` (window with sunset sky + skyline), `daylight-clock.png` (the `clock` type: orange daylight bar,
dashed ghost of the earlier bar, small sun = Sun's highest point). Scene template: `scene-templates/daylight-clock.json`.

## Added for Episode 10 (2026-12-10, visual-artist)
No new photos (reused `britain_snow_modis.jpg`, `snow_central_europe_modis.jpg`, credit "Image: NASA").
Drawings (own renderer, no outside source; `channel/library/drawings/`, transparent PNG), made by
`episodes/ep10-*/make_scenes.py`: `beanie.png` (red knitted woolly hat with ribs + white pompom; sized/placed by
`beanie_geom()` to sit exactly where `cartoon_person` hat="beanie" goes, so it can be held, moved onto the head and
left there), `arctic-suit-person.png` (1950s test person in a puffy purple Arctic suit, hood down = fur ruff, mittens,
bare head). Scene template: `scene-templates/body-heat-glow.json` (+ `body-heat-glow-preview.png`).

- `drawings/cartoon-you-cold.png` - Ep 10, drawn with the channel renderer (own work).
