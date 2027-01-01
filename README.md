# Voluntary Tax Portal (demonstration)

A one-page concept site that lets a fictional South Carolina taxpayer direct this year's tax bill: by area, department, budget line, or single block of road. **It is not a State of South Carolina website.** It files nothing, takes no payments and asks for no personal details.

Open `index.html` in a browser. It is self-contained and needs no server.

## Build

`python3 build.py` joins `src/` into `index.html`.

`tools/rebuild.sh` regenerates `src/data.json` from the saved copies in `sources/` (`tap1a.md agencies.json roads1.jsonl roads2.jsonl`), and prints any total that does not match the state's.

`node tools/make_images.js` redraws `favicon.ico`, `apple-touch-icon.png` and the link preview card `preview.png` from `src/icon.svg` and the page's own map. If the site moves, change the address in the `og:` tags in `src/index.html`.

## Sources

- 2026-27 budget, Part IA, ratified (H. 5126): scstatehouse.gov
- Department descriptions: SC.GOV agency listing
- State-maintained roads and programmed projects: SCDOT public ArcGIS layers (Richland County, ZIP 29201)
- Act 110 of 2026: SCDOR Information Letter 26-20

The page's About section lists every assumption. All budget sections match the printed totals except Section 108, whose own lines add up to $1 less than the state's total.

Roboto is included under the SIL Open Font License (`src/fonts/LICENSE`).
