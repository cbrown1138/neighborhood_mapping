# Neighborhood Mapping: Web App

React + Vite wireframe for the Montrose map, using [MapLibre GL JS](https://maplibre.org/) and the OpenFreeMap Positron basemap. No data is loaded yet.

## Run

```bash
npm install
npm run dev
```

Then open http://localhost:5173.

## Structure

```
src/
├── config.js              # Map center, basemap, ranking colors, data file paths
├── App.jsx                # Page layout and shared state (filter toggles, About panel)
├── index.css              # All styles
└── components/
    ├── Header.jsx         # Title, year selector (placeholder), Reset view, About
    ├── MapView.jsx        # MapLibre map; add parcel and boundary layers here
    ├── Legend.jsx         # Ranking toggles and counts (counts show "—" until data loads)
    └── AboutPanel.jsx     # About dialog with placeholder sections
public/data/               # Corridor GeoJSON (see Data below)
```

## Data

The map loads three files from `public/data/`, built by `../scripts/build_corridor_parcels.py`:

| File | Contents |
| --- | --- |
| `westheimer-parcels-2024.geojson` | Every 2024 HCAD parcel in a city block that fronts the corridor: `id` (HCAD account), `address`, `segment` (1-4), `block_id`, `stacked`, `year` |
| `westheimer-blocks.geojson` | The city blocks (areas enclosed by OpenStreetMap streets) along the corridor |
| `westheimer-corridor.geojson` | Corridor centerline, one line per segment |

To rebuild them from the repo root:

```bash
python3 -m venv .venv && .venv/bin/pip install -r scripts/requirements.txt
.venv/bin/python scripts/build_corridor_parcels.py --year 2024
```

Parcels have no `ranking` yet and draw in light gray. Once a `ranking` field (`positive`, `negative` or `neutral`) is added, they pick up the legend colors and the toggles filter them. To add another year, add it to `PARCELS` in the script and to `YEARS` in `src/config.js`.
