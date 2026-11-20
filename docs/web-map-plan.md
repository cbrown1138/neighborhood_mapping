# Web Map Plan

A plan for turning one year of processed, geolocated, ranked locations into an interactive web map of every property along the Lower Westheimer corridor: Westheimer Road from Shepherd Drive to Bagby Street, and Elgin Street from Bagby Street to Main Street, as defined by the City of Houston's Lower Westheimer Corridor Study. Each property is drawn as its parcel outline and filled with a color for its ranking.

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
| Data format | GeoJSON | Simple to produce and inspect. A single corridor holds few enough parcels that the file should stay small, even with several years of data |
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
| `segment` | integer | `2` | City study segment: 1 = Shepherd–Dunlavy, 2 = Dunlavy–Montrose, 3 = Montrose–Bagby, 4 = Elgin Street, Bagby–Main |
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
    "segment": 2,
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

- Every feature has a valid polygon (closed rings, no self-intersections) and is on the corridor parcel list.
- No parcels overlap each other.
- Every `ranking` value is exactly `positive`, `negative` or `neutral`.
- There are no duplicate `id` values.
- The counts for each ranking match the totals from the processing step.

### 4. Include the context layers

- `westheimer-corridor.geojson`: the outline around the corridor parcels, with one feature per segment (Shepherd–Dunlavy, Dunlavy–Montrose, Montrose–Bagby, Elgin Bagby–Main). Used to frame the map and label the segments.

## The Corridor Shape

The corridor runs east from Shepherd Drive along Westheimer to Bagby Street, then continues as Elgin Street to Main Street, so the study area is a long, thin strip rather than a block-shaped neighborhood. That affects the design:

- **Opening view:** fit the map to the corridor's bounds, so the whole street fills the screen. On a desktop the street runs across the screen. On a phone in portrait mode it will be small, so open slightly zoomed in on the middle of the corridor, and let users pan along it.
- **Moving along the street:** add buttons for the four segments the city study uses (Shepherd–Dunlavy, Dunlavy–Montrose, Montrose–Bagby, Elgin Bagby–Main). Tapping one moves the map there and shows that segment's counts in the legend.
- **Context:** leave non-corridor parcels off the map and keep the basemap's street labels, so attention stays on Westheimer while viewers can still see where they are.

## Map Design

### Layers (bottom to top)

1. **Basemap**: muted light style.
2. **Parcel fills**: every parcel filled with its ranking color. All three rankings, neutral included, are shown when the map loads and drawn the same way, at the same opacity.
3. **Parcel outlines**: a thin white line around each parcel so neighboring parcels with the same ranking stay distinguishable.
4. **Segment breaks**: short labeled markers at Dunlavy Street, Montrose Boulevard and Bagby Street showing where each segment starts and ends.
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

- **Zoomed out** (the whole corridor): small commercial parcels are only a few pixels wide. Make the white outlines thinner as the user zooms out, so they don't cover the fill colors.
- **Zoomed in** (a few blocks): outlines get thicker, and parcels are easy to click.
- Set a minimum zoom that keeps the whole corridor in view, so parcels never shrink to the point of being unreadable, and limit panning to the area around the corridor.

### Accessibility

- Blue and orange stay distinguishable for the common forms of color blindness, and both contrast clearly with the gray.
- Show the ranking in words in every popup and in the legend, so color isn't the only signal.
- Check the final colors with a color-blindness simulator before launch.
- Make sure the legend and filters work with a keyboard.

## Features

### Must have (first release)

- **Full-screen map** opening on the Westheimer corridor.
- **Segment buttons** to jump to Shepherd–Dunlavy, Dunlavy–Montrose, Montrose–Bagby or Elgin Street (Bagby–Main), with counts for each segment.
- **Color-coded parcels** using the blue, orange and gray scheme above, all visible on load.
- **Legend** listing each ranking with its color and count, for example "Positive (412)".
- **Filter toggles** in the legend to show or hide each ranking. All three start switched on.
- **Popup** on click or tap, showing name, address, category and ranking (and every tenant, for parcels with more than one).
- **Hover effect** on desktop: a pointer cursor and a highlighted parcel outline.
- **Zoom and reset controls**, plus a button to return to the full corridor.
- **Mobile layout**: the legend collapses into a button, and popups fit a phone screen.
- **About panel** explaining the project, the city's "main street" objective for Lower Westheimer, the ranking rules and the data sources (HCAD, Data Axle, the Lower Westheimer Corridor Study).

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
        └── westheimer-corridor.geojson
```

## Implementation Steps

1. **Set up the page.** Create `web/index.html` with MapLibre loaded from a CDN at a pinned version, add the basemap, and fit the map to the Westheimer corridor.
2. **Add the corridor layer.** Load `westheimer-corridor.geojson`, use it for the opening view and pan limits, and add the segment break markers and segment buttons.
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
- If the GeoJSON unexpectedly passes about 10 MB, or the map lags on phones, convert it to [PMTiles](https://protomaps.com/docs/pmtiles) with [tippecanoe](https://github.com/felt/tippecanoe).

## Decisions

- **Study area:** parcels along Westheimer Road from Shepherd Drive to Bagby Street and Elgin Street from Bagby Street to Main Street, in the city study's four segments.
- **Geometry:** parcel polygons only.
- **Neutral properties:** visible on load and drawn the same way as positive and negative.
- **Colors:** a color-blind-safe pair, blue for positive and orange for negative, with gray for neutral.

## Open Questions

- \[ \] Which year is the first release?
- \[ \] How is a single ranking chosen for a parcel with more than one establishment?
