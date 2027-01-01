# Voluntary Tax Portal (Demonstration)

A one-page concept site that lets a fictional South Carolina taxpayer direct this year's tax bill: by area, department, budget line, or single block of road. **It is not a State of South Carolina website.** It files nothing, takes no payments and asks for no personal details.

Live at <https://sc-liberty-net.github.io/sc-gov-tax-portal/>. To run it from your own computer, download the whole repository and open `index.html`. The page is self-contained except for the road finder, which loads one file per county from `roads/`.

## Build

`python3 build.py` joins `src/` into `index.html`. Edit `src/`, not `index.html`.

`tools/rebuild.sh` regenerates `src/data.json` from the saved copies in `sources/` (`tap1a.md agencies.json`), and prints any total that does not match the state's.

To refresh the roads:

1. `python3 tools/fetch_roads.py <folder>` downloads SCDOT's public layers, about 100 small requests spaced one second apart.
2. `python3 tools/build_roads.py <folder> <counties-10m.json>` writes `roads/` and `src/map.json`. The county outlines come from the `us-atlas` npm package.

`node tools/make_images.js` redraws `favicon.ico`, `apple-touch-icon.png` and the link preview card `preview.png` from `src/icon.svg` and the page's own map. If the site moves, change the address in the `og:` tags in `src/index.html`.

## Wording

Labels follow the Title Case rule: every word capitalized, "&" for "and", and the Oxford comma everywhere. Names from the budget are converted when shown, not in the data.

## Sources

- 2026-27 budget, Part IA, ratified (H. 5126): scstatehouse.gov
- Department descriptions: SC.GOV agency listing
- State-maintained roads and programmed projects: SCDOT public ArcGIS layers, all 46 counties
- County outlines: U.S. Census Bureau, through `us-atlas`
- Act 110 of 2026: SCDOR Information Letter 26-20

The page's About section lists every assumption. All budget sections match the printed totals except Section 108, whose own lines add up to $1 less than the state's total.

Roboto is included under the SIL Open Font License (`src/fonts/LICENSE`).
