# Neighborhood Mapping: Web App

React + Vite map of the Lower Westheimer corridor, using [MapLibre GL JS](https://maplibre.org/) and the OpenFreeMap Positron basemap. If the basemap can't load, the parcels draw on a plain background.

## Run

```bash
npm install
npm run dev
```

Then open http://localhost:5173.

## Deploy

Every push to `main` builds this folder and publishes it to GitHub Pages at https://cbrown1138.github.io/neighborhood_mapping/ (see `../.github/workflows/pages.yml`). The workflow can also be run by hand from the repo's Actions tab.

## Structure

```
src/
├── config.js              # Map view, basemap, ranking colors, data file paths
├── App.jsx                # Page layout and shared state (filter toggles, About panel)
├── index.css              # All styles
└── components/
    ├── Header.jsx         # Title, year selector (shown once there are two years), Reset view, About
    ├── MapView.jsx        # MapLibre map, parcel and boundary layers, parcel popup
    ├── Legend.jsx         # Ranking toggles and counts (counts show "—" until data loads)
    └── AboutPanel.jsx     # About dialog: study area, scoring, sources, limitations
public/                    # favicon.svg
vite.config.js             # Also serves ../data/processed/ at data/ (see Data below)
```

## Data

The map loads four files from `../data/processed/`, the only copy in the repo. A small plugin in `vite.config.js` serves that folder at `data/` in the dev server and copies it into `dist/data/` at build, so a rebuilt file shows up on the next page load with no copy step. The first three files are built by `../scripts/build_corridor_parcels.py` and the businesses file by `../scripts/build_corridor_businesses.py`:

| File | Contents |
| --- | --- |
| `westheimer-parcels-2024.geojson` | Every 2024 HCAD parcel in a city block that fronts the corridor: `id` (HCAD account), `address`, `segment` (1-4), `block_id`, `stacked`, `year` |
| `westheimer-blocks.geojson` | The city blocks (areas enclosed by OpenStreetMap streets) along the corridor |
| `westheimer-corridor.geojson` | Corridor centerline, one line per segment |
| `westheimer-businesses-2024.json` | HCAD business accounts keyed by parcel `id`: `name`, `address`, `sic`, `sic_description`, `sqft`, `match` (`exact` or `approximate`). Shown in the parcel popup |

Businesses come from HCAD's business personal property file, which has a site address but no parcel number. They're matched to parcels on house number, street name (ignoring direction, suffix and suite), with a ZIP the street has near the corridor, or else by the nearest house number on the same street, hundred block and side of the street (labelled "Matched by nearest address"). Only accounts for businesses operating at the site are kept; vehicle-only, home-business, leased-equipment, billboard, cell-site and utility accounts are dropped. The map shows trade names only: no legal owner names, phone numbers or mailing addresses. The same script writes fuller research tables to `data/interim/` (git-ignored). See `../docs/business-and-structure-sources.md` for match rates.

To rebuild them from the repo root:

```bash
python3 -m venv .venv && .venv/bin/pip install -r scripts/requirements.txt
.venv/bin/python scripts/build_corridor_parcels.py --year 2024
.venv/bin/python scripts/build_corridor_businesses.py --year 2024
.venv/bin/python scripts/rank_corridor_parcels.py --year 2024
```

### Rankings

`scripts/rank_corridor_parcels.py` grades every parcel and adds `score` (−1 to +1), `ranking` (`positive`, `neutral`, `negative`), `basis`, `category` and `state_class` to the parcels file, and `category` and `ranking` to each business. The first rule that applies sets the grade:

| `basis` | Rule | Score | 2024 parcels |
| --- | --- | --- | --- |
| `override` | Listed in `../data/reference/parcel-overrides.csv` (Houston Community College campus) | as listed | 13 |
| `businesses` | Floor-area-weighted mean of its businesses' rankings from `../data/reference/crosswalk.csv` (by SIC code) and `business-overrides.csv` (Shake Shack +1). A business with no square footage gets the median, 2,000 sq ft | −1 to +1 | 142 |
| `residential` | HCAD state class A, B, O or Z, no business | 0 | 611 |
| `gas station` | Convenience-market building plus fuel tanks or service-station paving | −1 | 0 (1756 Westheimer now has its gas station business on file) |
| `building` | Commercial building with no business on file, ranked by HCAD building type in `../data/reference/building-types.csv`, weighted by building floor area | −1 to +1 | 44 |
| `parking` | No building, paving covers at least half the land | −1 | 35 |
| `public strip` | No building, owned by the City of Houston or Harris County | 0 | 35 |
| `vacant` | Any other land with no building | −1 | 50 |
| (none) | No HCAD account record | unranked | 3 |

The map colors parcels on a scale from orange (−1) through gray (exactly 0) to blue (+1). Any score other than 0 starts at a light tint of its side, so a parcel's color always matches the legend toggle that filters it. The popup shows the basis, and lists every parcel under the click when several share an outline (condos).

The site is built with relative paths (`base: './'` in `vite.config.js`), so `npm run build` output in `dist/` works from any folder.

When a SIC code or building type the rules need isn't in the reference files (another year, a wider area), the script stops and lists the codes to add.

Parcels with no HCAD record have no `ranking` and draw in light gray. To add another year, add it to `PARCELS` in the script and to `YEARS` in `src/config.js`.
