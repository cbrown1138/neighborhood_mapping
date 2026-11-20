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
public/data/               # Put properties.geojson and montrose-boundary.geojson here
```

## Adding data later

1. Put `properties.geojson` and `montrose-boundary.geojson` in `public/data/`.
2. In `MapView.jsx`, on the map's `load` event, add the sources and layers described in `../docs/web-map-plan.md`.
3. Use the `visible` prop (already passed in from `App.jsx`) to filter the parcel layer by ranking.
