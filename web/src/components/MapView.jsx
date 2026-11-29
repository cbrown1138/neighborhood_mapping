import { forwardRef, useEffect, useImperativeHandle, useRef } from 'react'
import * as maplibregl from 'maplibre-gl'
import 'maplibre-gl/dist/maplibre-gl.css'
// MapLibre finds its web worker as a file next to its own module, which works with the dev server
// but not in a production build (the bundler doesn't emit it). Import it as an asset instead.
import workerUrl from 'maplibre-gl/dist/maplibre-gl-worker.mjs?url'
import {
  BASEMAP_STYLE,
  CORRIDOR_COLOR,
  FALLBACK_STYLE,
  INITIAL_VIEW,
  RANKINGS,
  SEGMENTS,
  UNRANKED_COLOR,
  dataUrls,
} from '../config'

maplibregl.setWorkerUrl(workerUrl)

const color = Object.fromEntries(RANKINGS.map((r) => [r.key, r.color]))
const light = Object.fromEntries(RANKINGS.map((r) => [r.key, r.light]))

// Score runs from -1 (all floor area negative) to +1 (all positive); mixed parcels get a blend.
// Gray is only for a score of exactly 0: any other score starts at a light tint of its side, so
// a parcel's color always matches the legend toggle that shows or hides it.
const EPS = 0.0005
const rankingColor = [
  'case',
  ['!', ['has', 'score']], UNRANKED_COLOR,
  ['==', ['get', 'score'], 0], color.neutral,
  [
    'interpolate', ['linear'], ['get', 'score'],
    -1, color.negative, -EPS, light.negative, EPS, light.positive, 1, color.positive,
  ],
]

// Leave room for the open legend on wider screens, so the west end isn't hidden under it.
const viewPadding = () => {
  const p = INITIAL_VIEW.padding
  return window.matchMedia('(max-width: 600px)').matches ? p : { top: p, bottom: p, right: p, left: p + 260 }
}

const RANK_LABEL = { 1: 'Positive', 0: 'Neutral', '-1': 'Negative' }
// How the parcel was graded (set by scripts/rank_corridor_parcels.py).
const BASIS_LABEL = {
  businesses: (p, b) => (b.length > 1 ? 'Businesses, weighted by floor area' : 'Business on the parcel'),
  override: (p) => p.category,
  residential: () => 'Residential parcel',
  'gas station': () => 'Gas station (HCAD building and fuel tanks)',
  building: (p) => `HCAD building type, no business on file: ${p.category}`,
  parking: () => 'Surface parking (no building, mostly paved)',
  'public strip': () => 'City or county right-of-way strip',
  vacant: () => 'Vacant land (no building)',
}

const formatScore = (s) => (s > 0 ? `+${s.toFixed(2)}` : s.toFixed(2))

// Parcels without a ranking are always shown; ranked ones follow the legend toggles.
const parcelFilter = (visible) => [
  'any',
  ['!', ['has', 'ranking']],
  ['in', ['get', 'ranking'], ['literal', RANKINGS.filter((r) => visible[r.key]).map((r) => r.key)]],
]

const titleCase = (s) => (s || '').toLowerCase().replace(/(^|[\s/&(-])\w/g, (c) => c.toUpperCase())

function businessList(businesses) {
  const section = document.createElement('div')
  section.className = 'popup__businesses'
  const h = document.createElement('h4')
  h.textContent = businesses.length ? `Businesses (${businesses.length})` : 'Businesses'
  section.append(h)
  if (!businesses.length) {
    const none = document.createElement('p')
    none.className = 'popup__empty'
    none.textContent = 'No HCAD business accounts on file for this parcel.'
    section.append(none)
    return section
  }
  const ul = document.createElement('ul')
  for (const b of businesses) {
    const li = document.createElement('li')
    const name = document.createElement('span')
    name.className = 'popup__biz-name'
    name.textContent = b.name
    const meta = document.createElement('span')
    meta.className = 'popup__biz-meta'
    meta.textContent = [titleCase(b.sic_description), b.address, b.sqft && `${b.sqft.toLocaleString()} sq ft`]
      .filter(Boolean)
      .join(' · ')
    const rank = document.createElement('span')
    rank.className = 'popup__biz-rank'
    if (b.ranking == null) {
      rank.textContent = `${b.category} · not scored`
    } else {
      rank.textContent = `${b.category} · ${RANK_LABEL[b.ranking]} (${b.ranking > 0 ? '+' : ''}${b.ranking})`
      rank.style.borderLeftColor = color[RANK_LABEL[b.ranking].toLowerCase()]
    }
    li.append(name, meta, rank)
    if (b.match === 'approximate') {
      const note = document.createElement('span')
      note.className = 'popup__biz-note'
      note.textContent = 'Matched by nearest address'
      li.append(note)
    }
    ul.append(li)
  }
  section.append(ul)
  return section
}

function parcelDetails(p, businesses, inStack = false) {
  const frag = document.createDocumentFragment()
  const rows = [
    ['Address', p.address || '—'],
    ['HCAD account', p.id],
    ['Segment', `${p.segment}: ${SEGMENTS[p.segment] ?? ''}`],
    [
      'Ranking',
      p.ranking
        ? `${p.ranking[0].toUpperCase() + p.ranking.slice(1)} (${formatScore(p.score)})`
        : 'Not ranked (no HCAD record)',
    ],
  ]
  const basis = BASIS_LABEL[p.basis]?.(p, businesses)
  if (basis) rows.push(['Basis', basis])
  if (p.paved_sqft) {
    const pct = `${Math.round(p.paved_share * 100)}% of the land`
    rows.push(['Paved', `${p.paved_sqft.toLocaleString()} sq ft (${pct})`])
  }
  if (p.use_score != null) rows.push(['Before paving', `${formatScore(p.use_score)}, lowered for paved share`])
  if (p.stacked && !inStack) rows.push(['Note', 'Stacked parcel (shares a footprint, e.g. condo)'])
  const dl = document.createElement('dl')
  for (const [k, v] of rows) {
    const dt = document.createElement('dt')
    dt.textContent = k
    const dd = document.createElement('dd')
    dd.textContent = v
    dl.append(dt, dd)
  }
  frag.append(dl, businessList(businesses))
  return frag
}

const rankingText = (p) =>
  p.ranking ? `${p.ranking[0].toUpperCase() + p.ranking.slice(1)} (${formatScore(p.score)})` : 'Not ranked'

// One parcel, or every parcel under the click when several share an outline (condos, stacked
// accounts). Parcels with no business that match on address and grade (condo units, a campus
// split into accounts) are summed up in one line; the rest are listed in full.
function popupContent(parcels, businesses) {
  const root = document.createElement('div')
  root.className = 'popup'
  const title = document.createElement('strong')
  const first = parcels[0]
  title.textContent = first.name || first.address || 'No address'
  root.append(title)
  if (parcels.length === 1) {
    root.append(parcelDetails(first, businesses[first.id] ?? []))
    return root
  }
  const intro = document.createElement('p')
  intro.className = 'popup__stack-note'
  intro.textContent = `${parcels.length} HCAD parcels share this outline.`
  root.append(intro)

  const groups = new Map()
  for (const p of parcels) {
    const key = businesses[p.id]?.length ? p.id : [p.address, p.basis, p.category, p.score].join('|')
    groups.set(key, [...(groups.get(key) ?? []), p])
  }
  for (const group of groups.values()) {
    const p = group[0]
    const section = document.createElement('section')
    section.className = 'popup__stack-item'
    const h = document.createElement('h4')
    h.textContent = p.address || 'No address'
    section.append(h)
    if (group.length > 1) {
      const line = document.createElement('p')
      line.className = 'popup__stack-homes'
      const what = p.basis === 'residential' ? 'residential units' : `parcels: ${BASIS_LABEL[p.basis]?.(p, []) ?? p.category ?? ''}`
      line.textContent = `${group.length} ${what} · ${rankingText(p)}`
      section.append(line)
    } else {
      section.append(parcelDetails(p, businesses[p.id] ?? [], true))
    }
    root.append(section)
  }
  return root
}

const FIT_MARGIN = 12

const overlaps = (a, b) => a.left < b.right && a.right > b.left && a.top < b.bottom && a.bottom > b.top

// Pan the map so the open popup sits inside the map and clear of the legend.
function fitPopup(map, popup, shrunk = false) {
  const content = popup.getElement()?.querySelector('.maplibregl-popup-content')
  if (!content) return
  const bounds = map.getContainer().getBoundingClientRect()
  const r = content.getBoundingClientRect()

  // Smallest shift that keeps the popup inside the map on one axis.
  const clamp = (lo, hi, min, max) => {
    if (hi - lo > max - min || lo < min) return lo - min
    if (hi > max) return hi - max
    return 0
  }
  const inMap = {
    dx: clamp(r.left, r.right, bounds.left + FIT_MARGIN, bounds.right - FIT_MARGIN),
    dy: clamp(r.top, r.bottom, bounds.top + FIT_MARGIN, bounds.bottom - FIT_MARGIN),
  }
  let shift = inMap

  const legend = document.querySelector('.legend')?.getBoundingClientRect()
  const moved = (s) => ({ left: r.left - s.dx, right: r.right - s.dx, top: r.top - s.dy, bottom: r.bottom - s.dy })
  const fitsInMap = (box) =>
    box.left >= bounds.left + FIT_MARGIN - 1 &&
    box.right <= bounds.right - FIT_MARGIN + 1 &&
    box.top >= bounds.top + FIT_MARGIN - 1 &&
    box.bottom <= bounds.bottom - FIT_MARGIN + 1
  if (legend && overlaps(moved(inMap), legend)) {
    // Try placing the popup right of, below, or above the legend; keep the first that fits.
    const candidates = [
      { dx: r.left - (legend.right + FIT_MARGIN), dy: inMap.dy },
      { dx: inMap.dx, dy: r.top - (legend.bottom + FIT_MARGIN) },
      { dx: inMap.dx, dy: r.bottom - (legend.top - FIT_MARGIN) },
    ]
    const fit = candidates.find((s) => fitsInMap(moved(s)) && !overlaps(moved(s), legend))
    if (!fit && !shrunk) {
      // Too tall to sit beside the legend (e.g. on a phone): shrink it to the free space
      // above or below the legend, then place it again.
      const room = Math.max(
        legend.top - bounds.top - 2 * FIT_MARGIN,
        bounds.bottom - legend.bottom - 2 * FIT_MARGIN,
      )
      const body = content.querySelector('.popup')
      if (body && room >= 200 && r.height > room) {
        body.style.maxHeight = `${body.clientHeight - (r.height - room)}px`
        return fitPopup(map, popup, true)
      }
    }
    shift = fit ?? inMap
  }
  if (Math.abs(shift.dx) > 0.5 || Math.abs(shift.dy) > 0.5) map.panBy([shift.dx, shift.dy], { duration: 300 })
}

// Full-screen MapLibre map with the corridor parcels.
const MapView = forwardRef(function MapView({ visible, year, onData, onError }, ref) {
  const containerRef = useRef(null)
  const mapRef = useRef(null)
  const visibleRef = useRef(visible)
  visibleRef.current = visible

  useImperativeHandle(ref, () => ({
    resetView() {
      mapRef.current?.fitBounds(INITIAL_VIEW.bounds, { padding: viewPadding() })
    },
  }))

  useEffect(() => {
    // Start on a blank style and switch to the basemap once its style file loads. If it can't
    // load, the parcels still draw on the blank style (MapLibre never finishes loading a style
    // URL that fails, so the data layers would never be added).
    const map = new maplibregl.Map({
      container: containerRef.current,
      style: FALLBACK_STYLE,
      bounds: INITIAL_VIEW.bounds,
      fitBoundsOptions: { padding: viewPadding() },
      attributionControl: { compact: true },
    })
    map.addControl(new maplibregl.NavigationControl(), 'top-right')
    map.addControl(new maplibregl.ScaleControl({ unit: 'imperial' }), 'bottom-right')
    mapRef.current = map

    const urls = dataUrls(year)
    let hoveredId = null
    const popup = new maplibregl.Popup({ closeButton: true, maxWidth: '320px' })

    // The popup's height is capped to the map's (see .popup in index.css) so it can always fit.
    const setMapHeight = () =>
      map.getContainer().style.setProperty('--map-h', `${map.getContainer().clientHeight}px`)
    setMapHeight()
    map.on('resize', setMapHeight)

    // Fetch the data while the basemap loads, not after.
    const json = (url) => fetch(url).then((r) => (r.ok ? r.json() : Promise.reject(new Error(`${r.status} ${url}`))))
    const data = Promise.all([json(urls.parcels), json(urls.businesses).catch(() => ({}))])
    data.catch(() => onError?.(true))

    // styleGen counts style loads; styleReady is false while a new style is still loading.
    let styleGen = 0
    let styleReady = false
    fetch(BASEMAP_STYLE)
      .then((r) => (r.ok ? r.json() : null))
      .catch(() => null)
      .then((style) => {
        if (!style || mapRef.current !== map) return
        styleReady = false
        map.setStyle(style, { diff: false })
      })

    // Runs on every style load (the blank style, then the basemap), adding the data layers to each.
    // Map-level event handlers survive a style change, so they're added only once.
    let handlersAdded = false
    const addData = async () => {
      const gen = ++styleGen
      styleReady = true
      let parcels, businesses
      try {
        ;[parcels, businesses] = await data
      } catch {
        return
      }
      // If the style changed while the data loaded, the next style.load adds the layers instead.
      if (mapRef.current !== map || gen !== styleGen || !styleReady || map.getSource('parcels')) return
      onError?.(false)
      for (const f of parcels.features) {
        f.properties.business_count = businesses[f.properties.id]?.length ?? 0
      }
      onData?.(parcels)

      map.addSource('parcels', { type: 'geojson', data: parcels, promoteId: 'id' })
      map.addSource('blocks', { type: 'geojson', data: urls.blocks })
      map.addSource('corridor', { type: 'geojson', data: urls.corridor })

      map.addLayer({
        id: 'parcels-fill',
        type: 'fill',
        source: 'parcels',
        filter: parcelFilter(visibleRef.current),
        paint: { 'fill-color': rankingColor, 'fill-opacity': 0.85 },
      })
      map.addLayer({
        id: 'parcels-line',
        type: 'line',
        source: 'parcels',
        filter: parcelFilter(visibleRef.current),
        paint: {
          'line-color': '#ffffff',
          'line-width': ['interpolate', ['linear'], ['zoom'], 13, 0.3, 17, 1.5],
        },
      })
      map.addLayer({
        id: 'blocks-line',
        type: 'line',
        source: 'blocks',
        paint: {
          'line-color': '#5b6470',
          'line-width': ['interpolate', ['linear'], ['zoom'], 13, 0.8, 17, 2],
        },
      })
      map.addLayer({
        id: 'corridor-line',
        type: 'line',
        source: 'corridor',
        paint: { 'line-color': CORRIDOR_COLOR, 'line-width': 2, 'line-dasharray': [2, 1.5] },
      })
      map.addLayer({
        id: 'parcels-highlight',
        type: 'line',
        source: 'parcels',
        paint: {
          'line-color': '#111111',
          'line-width': ['case', ['boolean', ['feature-state', 'hover'], false], 2.5, 0],
        },
      })

      if (handlersAdded) return
      handlersAdded = true
      map.on('mousemove', 'parcels-fill', (e) => {
        map.getCanvas().style.cursor = 'pointer'
        const id = e.features[0]?.id
        if (id === hoveredId) return
        if (hoveredId != null) map.setFeatureState({ source: 'parcels', id: hoveredId }, { hover: false })
        hoveredId = id
        map.setFeatureState({ source: 'parcels', id }, { hover: true })
      })
      map.on('mouseleave', 'parcels-fill', () => {
        map.getCanvas().style.cursor = ''
        if (hoveredId != null) map.setFeatureState({ source: 'parcels', id: hoveredId }, { hover: false })
        hoveredId = null
      })
      map.on('click', 'parcels-fill', (e) => {
        // Every parcel under the click, not only the top one; condos stack many on one outline.
        const seen = new Set()
        const parcels = e.features.map((f) => f.properties).filter((p) => !seen.has(p.id) && seen.add(p.id))
        popup.setLngLat(e.lngLat).setDOMContent(popupContent(parcels, businesses)).addTo(map)
        fitPopup(map, popup)
      })
    }
    map.on('style.load', addData)

    return () => {
      popup.remove()
      map.remove()
      mapRef.current = null
    }
  }, [year, onData, onError])

  // Apply legend toggles.
  useEffect(() => {
    const map = mapRef.current
    if (!map?.getLayer('parcels-fill')) return
    map.setFilter('parcels-fill', parcelFilter(visible))
    map.setFilter('parcels-line', parcelFilter(visible))
  }, [visible])

  return <div ref={containerRef} className="map" aria-label="Map of the Lower Westheimer corridor" />
})

export default MapView
