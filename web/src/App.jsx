import { useRef, useState } from 'react'
import Header from './components/Header'
import MapView from './components/MapView'
import Legend from './components/Legend'
import AboutPanel from './components/AboutPanel'
import { RANKINGS } from './config'

export default function App() {
  const mapRef = useRef(null)
  const [aboutOpen, setAboutOpen] = useState(false)
  const [visible, setVisible] = useState(
    Object.fromEntries(RANKINGS.map((r) => [r.key, true])),
  )

  const toggleRanking = (key) => setVisible((v) => ({ ...v, [key]: !v[key] }))

  return (
    <div className="app">
      <Header
        onAbout={() => setAboutOpen(true)}
        onReset={() => mapRef.current?.resetView()}
      />
      <main className="map-area">
        <MapView ref={mapRef} visible={visible} />
        <Legend visible={visible} onToggle={toggleRanking} />
      </main>
      {aboutOpen && <AboutPanel onClose={() => setAboutOpen(false)} />}
    </div>
  )
}
