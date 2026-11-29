// Central settings for the map. Update these when real data is ready.

export const BASEMAP_STYLE = 'https://tiles.openfreemap.org/styles/positron'

// Lower Westheimer corridor (Shepherd Dr to Main St).
export const INITIAL_VIEW = {
  bounds: [
    [-95.4115, 29.7355],
    [-95.3755, 29.7495],
  ],
  padding: 40,
}

// Ranking colors (color-blind-safe pair, see docs/web-map-plan.md). `light` is the half-strength
// tint used for scores just above or below 0, so every parcel's color matches its legend toggle.
export const RANKINGS = [
  { key: 'positive', label: 'Positive', color: '#2c7bb6', light: '#658caa' },
  { key: 'neutral', label: 'Neutral', color: '#9e9e9e' },
  { key: 'negative', label: 'Negative', color: '#e66101', light: '#c28050' },
]

// Parcels that have no ranking yet.
export const UNRANKED_COLOR = '#c9cfd6'
export const CORRIDOR_COLOR = '#3b3f46'

export const SEGMENTS = {
  1: 'Shepherd Dr to Dunlavy St',
  2: 'Dunlavy St to Montrose Blvd',
  3: 'Montrose Blvd to Bagby St',
  4: 'Bagby St to Main St (Elgin St)',
}

export const YEARS = [2024]

// Built by the scripts in ../scripts/ into ../data/processed/, which vite.config.js serves at data/.
// Resolved against the page, so the site also works when hosted under a sub-path.
const dataUrl = (file) => new URL(`${import.meta.env.BASE_URL}data/${file}`, window.location.href).href
export const dataUrls = (year) => ({
  parcels: dataUrl(`westheimer-parcels-${year}.geojson`),
  // { parcel id: [business, ...] }, built by scripts/build_corridor_businesses.py
  businesses: dataUrl(`westheimer-businesses-${year}.json`),
  blocks: dataUrl('westheimer-blocks.geojson'),
  corridor: dataUrl('westheimer-corridor.geojson'),
})

// Shown instead of the basemap if its style can't be loaded, so the parcels still draw.
export const FALLBACK_STYLE = {
  version: 8,
  sources: {},
  layers: [{ id: 'background', type: 'background', paint: { 'background-color': '#f2f3f5' } }],
}
