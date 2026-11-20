// Central settings for the map. Update these when real data is ready.

export const BASEMAP_STYLE = 'https://tiles.openfreemap.org/styles/positron'

// Houston, centered near Montrose.
export const INITIAL_VIEW = {
  center: [-95.3905, 29.7445],
  zoom: 11,
}

// Ranking colors (color-blind-safe pair, see docs/web-map-plan.md).
export const RANKINGS = [
  { key: 'positive', label: 'Positive', color: '#2c7bb6' },
  { key: 'neutral', label: 'Neutral', color: '#9e9e9e' },
  { key: 'negative', label: 'Negative', color: '#e66101' },
]

// Data files (place them in web/public/data/ later).
export const DATA_URLS = {
  properties: '/data/properties.geojson',
  boundary: '/data/montrose-boundary.geojson',
}
