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
