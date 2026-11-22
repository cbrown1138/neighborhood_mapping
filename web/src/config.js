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

// Ranking colors (color-blind-safe pair, see docs/web-map-plan.md).
export const RANKINGS = [
  { key: 'positive', label: 'Positive', color: '#2c7bb6' },
  { key: 'neutral', label: 'Neutral', color: '#9e9e9e' },
  { key: 'negative', label: 'Negative', color: '#e66101' },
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

// Built by scripts/build_corridor_parcels.py and copied into web/public/data/.
export const dataUrls = (year) => ({
  parcels: `/data/westheimer-parcels-${year}.geojson`,
  // { parcel id: [business, ...] }, built by scripts/build_corridor_businesses.py
  businesses: `/data/westheimer-businesses-${year}.json`,
  blocks: '/data/westheimer-blocks.geojson',
  corridor: '/data/westheimer-corridor.geojson',
})
