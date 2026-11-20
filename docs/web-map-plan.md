# Web Map Plan

A plan for turning one year of processed, geolocated, ranked locations into an interactive web map of every property in the Montrose study area. Each property is drawn as its parcel outline and filled with a color for its ranking.

| Ranking | Color | Hex |
| --- | --- | --- |
| Positive | Blue | `#2c7bb6` |
| Negative | Orange | `#e66101` |
| Neutral | Gray | `#9e9e9e` |

Blue and orange replace the original green and red because people with red-green color blindness can tell them apart (see [Accessibility](#accessibility)).

## Assumptions

- Data gathering, cleaning and classification are finished.
- Each record has a parcel polygon (from HCAD parcel data) and one ranking: `positive`, `negative` or `neutral`.
- The data covers a single year. The design should still allow more years to be added later without a rebuild.
- There is no Esri license, so the map uses only open-source tools and free hosting.

## Tech Stack

| Piece | Choice | Why |
| --- | --- | --- |
| Map library | [MapLibre GL JS](https://maplibre.org/) | Open source, fast with thousands of features, supports data-driven styling and filtering |
| Basemap | A muted light basemap, such as [OpenFreeMap](https://openfreemap.org/) Positron or CARTO Positron | Gray streets and labels let the green and red stand out |
| Data format | GeoJSON (switch to [PMTiles](https://protomaps.com/docs/pmtiles) if the file grows past about 10 MB) | GeoJSON is simple to produce and inspect; PMTiles keeps large datasets fast. Parcel polygons are much larger than points, so PMTiles is more likely to be needed |
| Front end | React | Easy to maintain, and enough for a single map page |
| Hosting | GitHub Pages | Free, static, and deploys from the repo |

## Data Preparation

### 1. Export to GeoJSON

Export the processed parcels as a GeoJSON `FeatureCollection` of `Polygon` and `MultiPolygon` features in WGS 84 (EPSG:4326), which is what web maps expect. HCAD data is often in the Texas State Plane projection, so reproject it if needed.

One feature represents one parcel. If a parcel holds more than one establishment (for example, a strip center with a café and a vape shop), the processing step needs a rule for the parcel's single ranking, such as "negative if any tenant is negative" or "the ranking of the largest tenant". The popup can still list every tenant.

Each feature carries these properties:

| Field | Type | Example | Notes |
| --- | --- | --- | --- |
| `id` | string | `"0123450000012"` | HCAD account number or another unique ID |
| `name` | string | `"Brasil Café"` | Business or place name; blank for residential |
| `address` | string | `"2604 Dunlavy St"` | Street address |
| `category` | string | `"Café"` | Specific category from the classification table |
| `ranking` | string | `"positive"` | One of `positive`, `negative`, `neutral` |
| `year` | integer | `2025` | Year the record describes |

```
{
  "type": "Feature",
  "geometry": {
    "type": "Polygon",
    "coordinates": [[
      [-95.39835, 29.74598], [-95.39805, 29.74598],
      [-95.39805, 29.74622], [-95.39835, 29.74622],
      [-95.39835, 29.74598]
    ]]
  },
  "properties": {
    "id": "0123450000012",
    "name": "Brasil Café",
    "address": "2604 Dunlavy St",
    "category": "Café",
    "ranking": "positive",
    "year": 2025
  }
}
```

### 2. Reduce file size

- Round coordinates to 6 decimal places (about 10 cm of precision).
- Simplify parcel polygons slightly with [mapshaper](https://mapshaper.org/), using its option that keeps shared edges intact, so neighboring parcels don't develop gaps or overlaps. Keep simplification light: parcel shapes are the whole map.
- Drop any fields the map doesn't display.

### 3. Validate

Before publishing, check that:

- Every feature has a valid polygon (closed rings, no self-intersections) inside the study area boundary.
- No parcels overlap each other.
- Every `ranking` value is exactly `positive`, `negative` or `neutral`.
- There are no duplicate `id` values.
- The counts for each ranking match the totals from the processing step.

### 4. Include the study area boundary

Export the Montrose Community Tabulation Area boundary as a separate `montrose-boundary.geojson`, so the map can outline the area being studied.

## Map Design

### Layers (bottom to top)

1. **Basemap**: muted light style.
2. **Parcel fills**: every parcel filled with its ranking color. All three rankings, neutral included, are shown when the map loads and drawn the same way, at the same opacity.
3. **Parcel outlines**: a thin white line around each parcel so neighboring parcels with the same ranking stay distinguishable.
4. **Study area boundary**: dark outline with no fill, drawn on top of the parcels.
5. **Highlight**: a thicker dark outline on the parcel under the cursor or the selected parcel.

All parcels come from one data source. MapLibre colors each one from its `ranking` field:

```
"fill-color": [
  "match", ["get", "ranking"],
  "positive", "#2c7bb6",
  "negative", "#e66101",
  "#9e9e9e"
],
"fill-opacity": 0.85
```

Load the source with `promoteId: "id"` so hover and selection highlights can use MapLibre feature state.

### Parcels at different zoom levels

- **Zoomed out** (whole neighborhood): small commercial parcels are only a few pixels wide. Make the white outlines thinner as the user zooms out, so they don't cover the fill colors.
- **Zoomed in** (a few blocks): outlines get thicker, and parcels are easy to click.
- Set a minimum zoom that keeps the whole study area in view, so parcels never shrink to the point of being unreadable.

### Accessibility

- Blue and orange stay distinguishable for the common forms of color blindness, and both contrast clearly with the gray.
- Show the ranking in words in every popup and in the legend, so color isn't the only signal.
- Check the final colors with a color-blindness simulator before launch.
- Make sure the legend and filters work with a keyboard.

## Features

### Must have (first release)

- **Full-screen map** opening on the Montrose boundary.
- **Color-coded parcels** using the blue, orange and gray scheme above, all visible on load.
- **Legend** listing each ranking with its color and count, for example "Positive (412)".
- **Filter toggles** in the legend to show or hide each ranking. All three start switched on.
- **Popup** on click or tap, showing name, address, category and ranking (and every tenant, for parcels with more than one).
- **Hover effect** on desktop: a pointer cursor and a highlighted parcel outline.
- **Zoom and reset controls**, plus a button to return to the full study area.
- **Mobile layout**: the legend collapses into a button, and popups fit a phone screen.
- **About panel** explaining the project, the ranking rules and the data sources (HCAD, Data Axle).

### Should have

- **Address search** limited to properties in the dataset.
- **Category filter**, for example to show only cafés or only gas stations.
- **Summary stats** (the share of non-residential places that are positive and negative).
- **Shareable links**: the map position and filters saved in the URL.

### Later (multi-year and story map)

- **Year slider**. Every feature already carries a `year` field, so this becomes a filter on that field.
- **Change view** showing places that opened, closed or changed ranking between two years.
- **Story map sections**: scroll-driven text panels that move the map to specific places, using a library such as [Scrollama](https://github.com/russellsamora/scrollama), to recreate the ArcGIS StoryMap format.

## Project Structure

```
neighborhood_mapping/
├── README.md
├── docs/
│   └── web-map-plan.md
└── web/
    ├── index.html          # Page layout, map container, legend, about panel
    ├── css/
    │   └── style.css       # Layout, legend, popups, mobile styles
    ├── js/
    │   ├── map.js          # Map setup, layers, styling
    │   ├── legend.js       # Legend, counts, filter toggles
    │   └── popup.js        # Click and hover behavior
    └── data/
        ├── properties.geojson
        └── montrose-boundary.geojson
```

## Implementation Steps

1. **Set up the page.** Create `web/index.html` with MapLibre loaded from a CDN at a pinned version, add the basemap, and center the map on Montrose.
2. **Add the boundary.** Load `montrose-boundary.geojson` and draw the outline.
3. **Add the parcels.** Load `properties.geojson` as one source, with a fill layer colored by ranking, an outline layer, and a highlight layer.
4. **Build the legend.** Calculate counts from the data, and connect the toggles to the layer filters.
5. **Add popups and hover effects.**
6. **Make it work on phones.** Test at 375 px wide: collapsible legend, popups that fit, controls large enough to tap.
7. **Check accessibility.** Run a color-blindness simulation, test with a keyboard only, and check contrast in the legend and popups.
8. **Write the About panel.** Explain the ranking method, the data sources and the limitations.
9. **Test.** Check that legend counts match the validation totals, check random features against the source data, and test in Chrome, Safari, Firefox and on a phone.
10. **Deploy.** Publish the `web/` folder with GitHub Pages and add the live link to `README.md`.

## Performance Targets

- The map is usable within 3 seconds on a typical phone connection.
- Panning, zooming and toggling filters stay smooth.
- If the GeoJSON passes about 10 MB, or the map lags on phones, convert it to PMTiles with [tippecanoe](https://github.com/felt/tippecanoe).

## Decisions

- **Geometry:** parcel polygons only.
- **Neutral properties:** visible on load and drawn the same way as positive and negative.
- **Colors:** a color-blind-safe pair, blue for positive and orange for negative, with gray for neutral.

## Open Questions

- \[ \] Which year is the first release?
- \[ \] How is a single ranking chosen for a parcel with more than one establishment?
