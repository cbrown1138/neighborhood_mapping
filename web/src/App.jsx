import { useCallback, useRef, useState } from 'react'
import Header from './components/Header'
import MapView from './components/MapView'
import Legend from './components/Legend'
import AboutPanel from './components/AboutPanel'
import { RANKINGS, YEARS } from './config'

export default function App() {
  const mapRef = useRef(null)
  const [aboutOpen, setAboutOpen] = useState(false)
  const [year, setYear] = useState(YEARS[YEARS.length - 1])
  const [counts, setCounts] = useState({})
  const [error, setError] = useState(false)
  const [visible, setVisible] = useState(
    Object.fromEntries(RANKINGS.map((r) => [r.key, true])),
  )

  const toggleRanking = (key) => setVisible((v) => ({ ...v, [key]: !v[key] }))

  const handleData = useCallback((fc) => {
    const c = { total: fc.features.length, unranked: 0, stacked: 0 }
    for (const r of RANKINGS) c[r.key] = 0
    for (const f of fc.features) {
      const r = f.properties.ranking
      if (f.properties.stacked) c.stacked += 1
      if (r in c) c[r] += 1
      else c.unranked += 1
    }
    setCounts(c)
  }, [])

  return (
    <div className="app">
      <Header
        year={year}
        onYearChange={setYear}
        onAbout={() => setAboutOpen(true)}
        onReset={() => mapRef.current?.resetView()}
      />
      <main className="map-area">
        <MapView ref={mapRef} visible={visible} year={year} onData={handleData} onError={setError} />
        <Legend visible={visible} onToggle={toggleRanking} counts={counts} year={year} error={error} />
      </main>
      {aboutOpen && <AboutPanel onClose={() => setAboutOpen(false)} />}
    </div>
  )
}
