import { forwardRef, useEffect, useImperativeHandle, useRef } from 'react'
import * as maplibregl from 'maplibre-gl'
import 'maplibre-gl/dist/maplibre-gl.css'
import { BASEMAP_STYLE, INITIAL_VIEW } from '../config'

// Full-screen MapLibre map. Data layers (parcels, boundary) get added here later.
const MapView = forwardRef(function MapView(_props, ref) {
  const containerRef = useRef(null)
  const mapRef = useRef(null)

  useImperativeHandle(ref, () => ({
    resetView() {
      mapRef.current?.flyTo({ ...INITIAL_VIEW, essential: true })
    },
  }))

  useEffect(() => {
    const map = new maplibregl.Map({
      container: containerRef.current,
      style: BASEMAP_STYLE,
      center: INITIAL_VIEW.center,
      zoom: INITIAL_VIEW.zoom,
      attributionControl: { compact: true },
    })
    map.addControl(new maplibregl.NavigationControl(), 'top-right')
    map.addControl(new maplibregl.ScaleControl({ unit: 'imperial' }), 'bottom-right')
    mapRef.current = map

    // TODO: on 'load', add the boundary and parcel sources/layers.

    return () => {
      map.remove()
      mapRef.current = null
    }
  }, [])

  return <div ref={containerRef} className="map" aria-label="Map of Houston" />
})

export default MapView
